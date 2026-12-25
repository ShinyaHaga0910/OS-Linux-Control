import base64
import hashlib
import hmac
import html
import json
import os
import re
import secrets
import time
from datetime import datetime, timezone
from urllib.parse import quote

import boto3


TABLE_NAME = os.environ["TABLE_NAME"]
ADMIN_KEY_HASH = os.environ["ADMIN_KEY_HASH"]
REGISTRATION_KEY_HASH = os.environ["REGISTRATION_KEY_HASH"]
SESSION_TTL_SECONDS = int(os.environ.get("SESSION_TTL_SECONDS", "1800"))
DDB = boto3.client("dynamodb")
SERVER_ID_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
MISSION_RE = re.compile(r"^(?:M[0-7]|M6U|M6C|P[0-6]|P6U|P6C)$")


def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def response(status, body, content_type="application/json; charset=utf-8"):
    if not isinstance(body, str):
        body = json.dumps(body, ensure_ascii=False, separators=(",", ":"))
    is_html = content_type.startswith("text/html")
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": content_type,
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'" if is_html else "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
        },
        "body": body,
    }


def header(event, name):
    wanted = name.lower()
    for key, value in (event.get("headers") or {}).items():
        if key.lower() == wanted:
            return value or ""
    return ""


def parse_body(event):
    raw = event.get("body") or ""
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode("utf-8")
    if len(raw.encode("utf-8")) > 16384:
        raise ValueError("request body is too large")
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("JSON object required")
    return value


def valid_secret(candidate, expected_hash):
    return bool(candidate) and hmac.compare_digest(digest(candidate), expected_hash)


def text_field(body, name, maximum=128):
    value = body.get(name, "")
    if not isinstance(value, str) or len(value) > maximum:
        raise ValueError(f"invalid {name}")
    return value


def register(event):
    if not valid_secret(header(event, "X-JDU-Registration-Key"), REGISTRATION_KEY_HASH):
        return response(401, {"error": "unauthorized"})
    try:
        body = parse_body(event)
        server_id = text_field(body, "server_id", 64)
        token = text_field(body, "server_token", 256)
        if not SERVER_ID_RE.fullmatch(server_id) or len(token) < 32:
            raise ValueError("invalid server credentials")
        fields = {
            "hostname": text_field(body, "hostname"),
            "accountId": text_field(body, "account_id"),
            "instanceId": text_field(body, "instance_id"),
            "labVersion": text_field(body, "lab_version", 32),
        }
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError):
        return response(400, {"error": "invalid request"})

    stamp = now_iso()
    values = {
        ":kind": {"S": "server"},
        ":serverId": {"S": server_id},
        ":tokenHash": {"S": digest(token)},
        ":createdAt": {"S": stamp},
        ":updatedAt": {"S": stamp},
        ":empty": {"M": {}},
    }
    names = {"#kind": "kind"}
    assignments = [
        "#kind=:kind",
        "serverId=:serverId",
        "tokenHash=:tokenHash",
        "createdAt=if_not_exists(createdAt,:createdAt)",
        "updatedAt=:updatedAt",
        "missions=if_not_exists(missions,:empty)",
    ]
    for field_name, value in fields.items():
        values[f":{field_name}"] = {"S": value}
        assignments.append(f"{field_name}=:{field_name}")
    try:
        DDB.update_item(
            TableName=TABLE_NAME,
            Key={"pk": {"S": f"SERVER#{server_id}"}},
            UpdateExpression="SET " + ", ".join(assignments),
            ConditionExpression="attribute_not_exists(pk) OR tokenHash=:tokenHash",
            ExpressionAttributeNames=names,
            ExpressionAttributeValues=values,
        )
    except DDB.exceptions.ConditionalCheckFailedException:
        return response(409, {"error": "server id is already registered"})
    return response(200, {"ok": True, "server_id": server_id})


def registration_status(event):
    try:
        server_id = text_field(parse_body(event), "server_id", 64)
        if not SERVER_ID_RE.fullmatch(server_id):
            raise ValueError("invalid server id")
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError):
        return response(400, {"error": "invalid request"})
    authorization = header(event, "Authorization")
    token = authorization[7:] if authorization.startswith("Bearer ") else ""
    item = DDB.get_item(TableName=TABLE_NAME, Key={"pk": {"S": f"SERVER#{server_id}"}}, ConsistentRead=True).get("Item")
    if not item or not valid_secret(token, item.get("tokenHash", {}).get("S", "")):
        return response(401, {"error": "unauthorized"})
    return response(200, {
        "ok": True,
        "registered": True,
        "server_id": server_id,
        "instance_id": item.get("instanceId", {}).get("S", ""),
        "email_linked": bool(item.get("studentEmail", {}).get("S", "")),
    })


def link_email(event):
    try:
        body = parse_body(event)
        server_id = text_field(body, "server_id", 64)
        email = text_field(body, "student_email", 254).strip().lower()
        if (not SERVER_ID_RE.fullmatch(server_id) or
                not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+", email) or
                not email.endswith("@jdu.uz")):
            raise ValueError("invalid registration")
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError):
        return response(400, {"error": "invalid request"})
    authorization = header(event, "Authorization")
    token = authorization[7:] if authorization.startswith("Bearer ") else ""
    item = DDB.get_item(TableName=TABLE_NAME, Key={"pk": {"S": f"SERVER#{server_id}"}}, ConsistentRead=True).get("Item")
    if not item or not valid_secret(token, item.get("tokenHash", {}).get("S", "")):
        return response(401, {"error": "unauthorized"})
    DDB.update_item(
        TableName=TABLE_NAME, Key={"pk": {"S": f"SERVER#{server_id}"}},
        UpdateExpression="SET studentEmail=:studentEmail, updatedAt=:updatedAt",
        ExpressionAttributeValues={":studentEmail": {"S": email}, ":updatedAt": {"S": now_iso()}},
    )
    return response(200, {"ok": True})


def submit(event):
    try:
        body = parse_body(event)
        server_id = text_field(body, "server_id", 64)
        mission = text_field(body, "mission", 8).upper()
        if mission == "M0":
            mission = "P0"
        passed = body.get("passed")
        total = body.get("total")
        if not SERVER_ID_RE.fullmatch(server_id) or not MISSION_RE.fullmatch(mission):
            raise ValueError("invalid id")
        if isinstance(passed, bool) or isinstance(total, bool) or not isinstance(passed, int) or not isinstance(total, int):
            raise ValueError("invalid score")
        if passed < 0 or total < 1 or passed > total or total > 50:
            raise ValueError("invalid score")
        metadata = {
            "hostname": text_field(body, "hostname"),
            "accountId": text_field(body, "account_id"),
            "instanceId": text_field(body, "instance_id"),
            "labVersion": text_field(body, "lab_version", 32),
        }
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError):
        return response(400, {"error": "invalid request"})

    token_header = header(event, "Authorization")
    token = token_header[7:] if token_header.startswith("Bearer ") else ""
    item = DDB.get_item(TableName=TABLE_NAME, Key={"pk": {"S": f"SERVER#{server_id}"}}, ConsistentRead=True).get("Item")
    if not item or not valid_secret(token, item.get("tokenHash", {}).get("S", "")):
        return response(401, {"error": "unauthorized"})

    stamp = now_iso()
    mission_value = {
        "M": {
            "passed": {"N": str(passed)},
            "total": {"N": str(total)},
            "complete": {"BOOL": passed == total},
            "checkedAt": {"S": stamp},
        }
    }
    values = {":mission": mission_value, ":updatedAt": {"S": stamp}}
    assignments = ["missions.#mission=:mission", "updatedAt=:updatedAt"]
    for field_name, value in metadata.items():
        if value:
            values[f":{field_name}"] = {"S": value}
            assignments.append(f"{field_name}=:{field_name}")
    DDB.update_item(
        TableName=TABLE_NAME,
        Key={"pk": {"S": f"SERVER#{server_id}"}},
        UpdateExpression="SET " + ", ".join(assignments),
        ExpressionAttributeNames={"#mission": mission},
        ExpressionAttributeValues=values,
    )
    return response(200, {"ok": True, "server_id": server_id, "mission": mission})


def create_session(event):
    if not valid_secret(header(event, "X-JDU-Admin-Key"), ADMIN_KEY_HASH):
        return response(401, {"error": "unauthorized"})
    token = secrets.token_urlsafe(32)
    expires_at = int(time.time()) + SESSION_TTL_SECONDS
    DDB.put_item(
        TableName=TABLE_NAME,
        Item={
            "pk": {"S": f"SESSION#{digest(token)}"},
            "kind": {"S": "session"},
            "role": {"S": "teacher"},
            "createdAt": {"S": now_iso()},
            "expiresAt": {"N": str(expires_at)},
        },
    )
    context = event.get("requestContext") or {}
    domain = context.get("domainName", "")
    stage = context.get("stage", "$default")
    prefix = "" if stage == "$default" else f"/{stage}"
    url = f"https://{domain}{prefix}/dashboard?session={quote(token)}"
    return response(200, {"url": url, "expires_in_seconds": SESSION_TTL_SECONDS})


def create_student_session(event):
    try:
        server_id = text_field(parse_body(event), "server_id", 64)
        if not SERVER_ID_RE.fullmatch(server_id):
            raise ValueError("invalid server id")
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError):
        return response(400, {"error": "invalid request"})
    authorization = header(event, "Authorization")
    server_token = authorization[7:] if authorization.startswith("Bearer ") else ""
    server = DDB.get_item(TableName=TABLE_NAME, Key={"pk": {"S": f"SERVER#{server_id}"}}, ConsistentRead=True).get("Item")
    if not server or not valid_secret(server_token, attr_s(server, "tokenHash")):
        return response(401, {"error": "unauthorized"})
    token = secrets.token_urlsafe(32)
    lifetime = min(900, SESSION_TTL_SECONDS)
    DDB.put_item(TableName=TABLE_NAME, Item={
        "pk": {"S": f"STUDENT_SESSION#{digest(token)}"},
        "kind": {"S": "student_session"},
        **({"portalCode": {"S": issue_pair(server_id, server, lifetime)}} if PORTAL_CLIENT else {}),
        "role": {"S": "student"},
        "serverId": {"S": server_id},
        "serverTokenHash": {"S": attr_s(server, "tokenHash")},
        "createdAt": {"S": now_iso()},
        "expiresAt": {"N": str(int(time.time()) + lifetime)},
    })
    context = event.get("requestContext") or {}
    stage = context.get("stage", "$default")
    prefix = "" if stage == "$default" else f"/{stage}"
    url = f"https://{context.get('domainName', '')}{prefix}/student/progress?session={quote(token)}"
    return response(200, {"url": url, "expires_in_seconds": lifetime})


def scan_servers():
    items = []
    start_key = None
    while True:
        request = {
            "TableName": TABLE_NAME,
            "FilterExpression": "begins_with(pk,:prefix)",
            "ExpressionAttributeValues": {":prefix": {"S": "SERVER#"}},
        }
        if start_key:
            request["ExclusiveStartKey"] = start_key
        result = DDB.scan(**request)
        items.extend(result.get("Items", []))
        start_key = result.get("LastEvaluatedKey")
        if not start_key:
            return items


def attr_s(item, key):
    return item.get(key, {}).get("S", "")


def mission_score(missions, name):
    score = missions.get(name, {}).get("M")
    if name == "P0" and not score:
        score = missions.get("M0", {}).get("M")
    if not score:
        return None
    return {
        "passed": int(score.get("passed", {}).get("N", "0")),
        "total": int(score.get("total", {}).get("N", "0")),
        "complete": score.get("complete", {}).get("BOOL") is True,
        "checked_at": score.get("checkedAt", {}).get("S", ""),
    }


DISPLAY_MISSIONS = [("P0", "P0")]
for number in range(1, 7):
    DISPLAY_MISSIONS.extend([(f"P{number}", f"P{number}"), (f"M{number}", f"M{number}")])
DISPLAY_MISSIONS.append(("M7", "M7"))


DASHBOARD_TEXT = {
    "ja": {
        "title": "JDU Linux Lab 進捗",
        "personal_title": "JDU Linux Lab 自分の進捗",
        "intro": "P0～P6（練習）とM1～M7（課題）の最新結果です。30秒ごとに更新します。",
        "language": "表示言語",
        "teacher_email": "学生メール / Server ID",
        "personal_email": "登録メール / Server ID",
        "updated": "最終送信 (UTC)",
        "empty": "まだ進捗報告はありません。",
        "missing_email": "メール未登録",
        "table": "練習と課題の進捗",
        "teacher_footer": "閲覧URLは一定時間で失効します。登録メールは教員の進捗確認に使用します。入力したメールの本人確認は行っていません。",
        "personal_footer": "読み取り専用のページです。閲覧URLは15分以内に失効します。URLを他の人へ共有せず、共有PCでは利用後にページを閉じてください。再発行：CloudShellまたはUbuntuで jdu-my-progress。",
    },
    "uz": {
        "title": "JDU Linux Lab — Natijalar",
        "personal_title": "JDU Linux Lab — Mening natijalarim",
        "intro": "P0–P6 (mashqlar) va M1–M7 (topshiriqlar) bo‘yicha eng so‘nggi natijalar. Sahifa har 30 soniyada yangilanadi.",
        "language": "Sahifa tili",
        "teacher_email": "Talaba emaili / Server ID",
        "personal_email": "Ro‘yxatdan o‘tgan email / Server ID",
        "updated": "Oxirgi yuborilgan vaqt (UTC)",
        "empty": "Hozircha natija yuborilmagan.",
        "missing_email": "Email kiritilmagan",
        "table": "Mashqlar va topshiriqlar natijalari",
        "teacher_footer": "Ko‘rish havolasi ma’lum vaqtdan keyin bekor bo‘ladi. Email o‘qituvchi natijalarni tekshirishi uchun ishlatiladi. Email egasi tasdiqlanmagan.",
        "personal_footer": "Bu sahifa faqat ko‘rish uchun. Havola 15 daqiqadan so‘ng bekor bo‘ladi. Uni boshqalarga yubormang va umumiy kompyuterda ko‘rgach sahifani yoping. Yangi havola uchun CloudShell yoki Ubuntu’da jdu-my-progress buyrug‘ini bajaring.",
    },
    "ru": {
        "title": "JDU Linux Lab — Результаты",
        "personal_title": "JDU Linux Lab — Мои результаты",
        "intro": "Последние результаты упражнений P0–P6 и заданий M1–M7. Страница обновляется каждые 30 секунд.",
        "language": "Язык страницы",
        "teacher_email": "Email студента / Server ID",
        "personal_email": "Зарегистрированный email / Server ID",
        "updated": "Последняя отправка (UTC)",
        "empty": "Результаты пока не отправлены.",
        "missing_email": "Email не зарегистрирован",
        "table": "Результаты упражнений и заданий",
        "teacher_footer": "Ссылка для просмотра действует ограниченное время. Email используется преподавателем для проверки результатов. Принадлежность адреса студенту не подтверждена.",
        "personal_footer": "Эта страница доступна только для просмотра. Ссылка действует не более 15 минут. Не передавайте её другим и закройте страницу после работы на общем компьютере. Чтобы получить новую ссылку, выполните jdu-my-progress в CloudShell или Ubuntu.",
    },
}


def standard_mission_cell(name, score):
    if not score:
        return f'<td class="missing">{name}<br>—</td>'
    css = "done" if score["complete"] else "partial"
    return f'<td class="{css}">{name}<br>{score["passed"]}/{score["total"]}</td>'


def paired_mission_cell(missions, stored_name, display_name):
    ubuntu = mission_score(missions, f"{stored_name}U")
    cloud = mission_score(missions, f"{stored_name}C")
    if not ubuntu and not cloud:
        return f'<td class="missing">{display_name}<br>—</td>'
    passed = (ubuntu or {}).get("passed", 0) + (cloud or {}).get("passed", 0)
    ubuntu_text = f'{ubuntu["passed"]}/{ubuntu["total"]}' if ubuntu else "—/2"
    cloud_text = f'{cloud["passed"]}/{cloud["total"]}' if cloud else "—/4"
    complete = bool(ubuntu and cloud and ubuntu["complete"] and cloud["complete"])
    css = "done" if complete else "partial"
    return (
        f'<td class="{css}"><strong>{display_name} {passed}/6</strong><br>'
        f'<small>Ubuntu {ubuntu_text}<br>CloudShell {cloud_text}</small></td>'
    )


PORTAL_CLIENT = os.environ.get("PORTAL_CLIENT", "")
CHECKS_PAGE = ""  # embedded by tools/build-template.py


def checks_page():
    import gzip
    if not PORTAL_CLIENT or not CHECKS_PAGE:
        return response(404, {})
    nonce = secrets.token_urlsafe(24)
    page = gzip.decompress(base64.b64decode(CHECKS_PAGE)).decode("utf-8")
    result = response(200, page.replace("__CLIENT__", html.escape(PORTAL_CLIENT, quote=True))
                      .replace("__NONCE__", nonce), "text/html; charset=utf-8")
    result["headers"]["Content-Security-Policy"] = (
        "default-src 'none'; frame-ancestors 'none'; form-action 'none'; base-uri 'none'; "
        f"script-src 'nonce-{nonce}' https://accounts.google.com/gsi/client; "
        "frame-src https://accounts.google.com; style-src 'unsafe-inline' https://accounts.google.com/gsi/style; "
        "connect-src 'self' https://accounts.google.com/gsi/; img-src 'self' data: https://accounts.google.com"
    )
    result["headers"]["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return result


def read_record(key):
    return DDB.get_item(TableName=TABLE_NAME, Key={"pk": {"S": key}},
                        ConsistentRead=True).get("Item", {})


def issue_pair(server_id, server, lifetime):
    # Independent of the dashboard URL and the permanent Lab credential.
    code = secrets.token_urlsafe(16)
    DDB.put_item(TableName=TABLE_NAME, Item={
        "pk": {"S": "PAIR#" + digest(code)},
        "serverId": {"S": server_id},
        "serverTokenHash": server["tokenHash"],
        "expiresAt": {"N": str(int(time.time()) + lifetime)},
    })
    return code


def verified_server(record, email):
    server_id = attr_s(record, "serverId")
    if not SERVER_ID_RE.fullmatch(server_id):
        return None
    server = read_record("SERVER#" + server_id)
    if (attr_s(server, "studentEmail") == email and attr_s(server, "tokenHash")
            and server["tokenHash"] == record.get("serverTokenHash")):
        return server


def pair_student(event, identity, email):
    try:
        code = text_field(parse_body(event), "code", 22)
    except (ValueError, UnicodeDecodeError):
        return False
    if not re.fullmatch(r"[A-Za-z0-9_-]{22}", code):
        return False
    key = "PAIR#" + digest(code)
    pair = read_record(key)
    if not verified_server(pair, email):
        return False
    # DynamoDB TTL cleanup is asynchronous. Enforce expiry and consume atomically.
    try:
        DDB.delete_item(TableName=TABLE_NAME, Key={"pk": {"S": key}},
                        ConditionExpression="expiresAt > :now",
                        ExpressionAttributeValues={":now": {"N": str(int(time.time()))}})
    except DDB.exceptions.ConditionalCheckFailedException:
        return False
    DDB.put_item(TableName=TABLE_NAME, Item={
        "pk": {"S": identity}, "serverId": pair["serverId"],
        "serverTokenHash": pair["serverTokenHash"],
    })
    return True


def portal_scores(server):
    missions = server.get("missions", {}).get("M", {})
    scores = {}
    for name, _ in DISPLAY_MISSIONS:
        if name in {"P6", "M6"}:
            parts = [mission_score(missions, name + suffix) for suffix in ("U", "C")]
            if any(parts):
                scores[name] = {
                    "passed": sum(p["passed"] for p in parts if p), "total": 6,
                    "complete": all(p and p["complete"] for p in parts),
                    "ubuntu": parts[0], "cloud": parts[1],
                }
        elif (score := mission_score(missions, name)):
            scores[name] = score
    return scores


def current_job(server):
    job = read_record("CHECK#" + attr_s(server, "serverId"))
    if (not job or job.get("serverTokenHash") != server.get("tokenHash")
            or job.get("studentEmail") != server.get("studentEmail")):
        return {}
    if int(job["expiresAt"]["N"]) <= time.time():
        return {}
    state = attr_s(job, "jobState")
    if state in ("waiting", "running") and int(job["deadline"]["N"]) <= time.time():
        state = "expired"
    return {"task": attr_s(job, "task"), "state": state, "id": attr_s(job, "jobId")}


def request_check(event, server):
    try:
        task = text_field(parse_body(event), "task", 2)
    except (ValueError, UnicodeDecodeError):
        return False
    if task not in dict(DISPLAY_MISSIONS):
        return False
    now = int(time.time())
    try:
        DDB.put_item(TableName=TABLE_NAME, Item={
            "pk": {"S": "CHECK#" + attr_s(server, "serverId")},
            "jobId": {"S": secrets.token_hex(16)}, "task": {"S": task},
            "jobState": {"S": "waiting"}, "studentEmail": server["studentEmail"],
            "serverTokenHash": server["tokenHash"], "deadline": {"N": str(now + 60)},
            "expiresAt": {"N": str(now + 900)},
        }, ConditionExpression="attribute_not_exists(pk) OR deadline <= :now",
            ExpressionAttributeValues={":now": {"N": str(now)}})
    except DDB.exceptions.ConditionalCheckFailedException:
        pass  # Show the existing job instead of starting another one.
    return True


def lab_check(event):
    # The student's foreground CloudShell process only accepts a fixed course task ID.
    try:
        body = parse_body(event)
        server_id = text_field(body, "server_id", 64)
        if not SERVER_ID_RE.fullmatch(server_id):
            raise ValueError()
    except (ValueError, UnicodeDecodeError):
        return response(400, {})
    auth = header(event, "Authorization")
    server = read_record("SERVER#" + server_id)
    if not PORTAL_CLIENT or not auth.startswith("Bearer ") or not valid_secret(auth[7:], attr_s(server, "tokenHash")):
        return response(403, {})
    job = current_job(server)
    finishing = "id" in body
    expected = "running" if finishing else "waiting"
    if job.get("state") != expected or (finishing and job["id"] != body["id"]):
        return response(200, {})
    now = int(time.time())
    state = ("saved" if body.get("saved") is True else "failed") if finishing else "running"
    try:
        DDB.update_item(TableName=TABLE_NAME, Key={"pk": {"S": "CHECK#" + server_id}},
                        UpdateExpression="SET jobState=:state, deadline=:deadline",
                        ConditionExpression="jobId=:id AND jobState=:old AND deadline > :now",
                        ExpressionAttributeValues={
                            ":id": {"S": job["id"]}, ":old": {"S": expected}, ":state": {"S": state},
                            ":deadline": {"N": str(now if finishing else now + 210)}, ":now": {"N": str(now)},
                        })
    except DDB.exceptions.ConditionalCheckFailedException:
        return response(200, {})
    return response(200, {} if finishing else {"task": job["task"], "id": job["id"]})


def portal(event):
    context = event.get("requestContext", {})
    origin = "https://" + context.get("domainName", "")
    if not PORTAL_CLIENT or header(event, "Origin") not in ("", origin):
        return response(403, {"error": "forbidden"})
    route = event["routeKey"]
    # Only trust claims delivered by the HTTP API JWT authorizer.
    claims = event["requestContext"].get("authorizer", {}).get("jwt", {}).get("claims", {})
    subject = claims.get("sub", "")
    email = str(claims.get("email", "")).lower()
    if (claims.get("iss") != "https://accounts.google.com" or claims.get("aud") != PORTAL_CLIENT
            or claims.get("hd") != "jdu.uz" or str(claims.get("email_verified")).lower() != "true"
            or not re.fullmatch(r"[^@\s]+@jdu[.]uz", email) or not subject
            or not str(claims.get("exp")).isdigit() or int(claims["exp"]) <= time.time()):
        return response(403, {"error": "forbidden"})
    identity = "GOOGLE#" + digest(subject)
    if route == "POST /portal/link" and not pair_student(event, identity, email):
        return response(400, {"error": "invalid link"})
    server = verified_server(read_record(identity), email)
    if route == "POST /portal/check" and (not server or not request_check(event, server)):
        return response(400, {"error": "invalid task"})
    return response(200, {"job": current_job(server) if server else {}, "linked": bool(server), "expires": int(claims["exp"]),
                       "scores": portal_scores(server) if server else {}})


def dashboard(event, personal=False):
    query = event.get("queryStringParameters") or {}
    token = query.get("session", "")
    if not isinstance(token, str) or not token:
        return response(401, "Session URL is required.", "text/plain; charset=utf-8")
    requested_language = query.get("lang", "ja")
    language = requested_language if isinstance(requested_language, str) and requested_language in DASHBOARD_TEXT else "ja"
    labels = DASHBOARD_TEXT[language]
    namespace = "STUDENT_SESSION" if personal else "SESSION"
    item = DDB.get_item(TableName=TABLE_NAME, Key={"pk": {"S": f"{namespace}#{digest(token)}"}}, ConsistentRead=True).get("Item")
    expires_at = int(item.get("expiresAt", {}).get("N", "0")) if item else 0
    if expires_at <= int(time.time()):
        command = "jdu-my-progress" if personal else "jdu-dashboard"
        location = "CloudShell or Ubuntu" if personal else "CloudShell"
        return response(401, f"This URL is invalid or expired. Run {command} again in {location}.", "text/plain; charset=utf-8")

    if personal:
        server_id = attr_s(item, "serverId")
        requested_id = query.get("server_id", server_id)
        if attr_s(item, "role") != "student" or not SERVER_ID_RE.fullmatch(server_id) or requested_id != server_id:
            return response(403, {"error": "forbidden"})
        server = DDB.get_item(TableName=TABLE_NAME, Key={"pk": {"S": f"SERVER#{server_id}"}}, ConsistentRead=True).get("Item")
        if not server or not hmac.compare_digest(attr_s(server, "tokenHash"), attr_s(item, "serverTokenHash")):
            return response(401, {"error": "session no longer valid"})
        servers = [server]
    else:
        # Existing teacher sessions predating the explicit role remain valid in
        # the teacher-only namespace until their original expiry.
        if attr_s(item, "kind") != "session" or attr_s(item, "role") not in {"", "teacher"}:
            return response(403, {"error": "forbidden"})
        servers = scan_servers()

    rows = []
    for server in servers:
        missions = server.get("missions", {}).get("M", {})
        cells = [
            paired_mission_cell(missions, stored_name, display_name)
            if stored_name in {"P6", "M6"}
            else standard_mission_cell(display_name, mission_score(missions, stored_name))
            for display_name, stored_name in DISPLAY_MISSIONS
        ]
        email_label = html.escape(attr_s(server, "studentEmail")) or labels["missing_email"]
        server_label = html.escape(attr_s(server, "serverId"))
        rows.append((attr_s(server, "serverId"), f"<tr><th scope=row><strong>{email_label}</strong><br><small>{server_label}</small></th>{''.join(cells)}<td>{html.escape(attr_s(server, 'updatedAt'))}</td></tr>"))
    rows.sort(key=lambda pair: pair[0])
    body_rows = "".join(row for _, row in rows) or f'<tr><td colspan="16">{labels["empty"]}</td></tr>'
    title = labels["personal_title"] if personal else labels["title"]
    email_header = labels["personal_email"] if personal else labels["teacher_email"]
    footer = labels["personal_footer"] if personal else labels["teacher_footer"]
    session_value = html.escape(token, quote=True)
    language_buttons = "".join(
        f'<button type="submit" name="lang" value="{code}" lang="{code}" aria-pressed="{str(code == language).lower()}">{name}</button>'
        for code, name in (("ja", "日本語"), ("uz", "O‘zbekcha"), ("ru", "Русский"))
    )
    hint = ""
    if personal and PORTAL_CLIENT and attr_s(item, "portalCode"):
        label = {"ja": "教材サイトの初回連携コード（このページの有効期間内に1回のみ使用）",
                 "uz": "Darslik uchun bir martalik kod. Sahifa amal qilayotganda kiriting.",
                 "ru": "Одноразовый код для учебника. Введите его до истечения срока действия страницы."}
        hint = f'<p>{label[language]} <code>{html.escape(attr_s(item, "portalCode"))}</code></p>'
    page = f"""<!doctype html><html lang="{language}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="30"><title>{title}</title><style>body{{font-family:system-ui,sans-serif;margin:24px;background:#f4f6f8;color:#18212b}}h1{{font-size:1.35rem}}p{{color:#52606d}}nav form{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:16px 0}}button{{min-height:36px;padding:6px 12px;background:white;border:1px solid #8b9bab;border-radius:6px;color:#18212b;cursor:pointer}}button[aria-pressed=true]{{background:#174f83;color:white;border-color:#174f83}}button:focus-visible{{outline:3px solid #c14c00;outline-offset:2px}}.wrap{{overflow:auto;background:white;border:1px solid #d9e2ec;border-radius:10px}}table{{border-collapse:separate;border-spacing:0;width:100%;min-width:1500px}}th,td{{padding:10px;border-bottom:1px solid #e6eaf0;text-align:center}}th:first-child{{text-align:left;position:sticky;left:0;min-width:220px}}tbody th{{background:white;z-index:1}}thead th:first-child{{z-index:3}}thead th{{background:#edf2f7;position:sticky;top:0;z-index:2}}td span,small{{color:#66788a}}.done{{background:#e5f7ea;color:#176b32}}.partial{{background:#fff3d6;color:#815500}}.missing{{color:#8997a5}}footer{{margin-top:12px;font-size:.85rem;color:#66788a}}</style></head><body><header><nav aria-label="{labels['language']}"><form method="get"><span>{labels['language']}:</span><input type="hidden" name="session" value="{session_value}">{language_buttons}</form></nav></header><main><h1>{title}</h1>{hint}<p>{labels['intro']}</p><div class="wrap" role="region" aria-label="{labels['table']}" tabindex="0"><table><caption>{labels['table']}</caption><thead><tr><th scope="col">{email_header}</th>{''.join(f'<th scope="col">{name}</th>' for name, _ in DISPLAY_MISSIONS)}<th scope="col">{labels['updated']}</th></tr></thead><tbody>{body_rows}</tbody></table></div></main><footer>{footer}</footer></body></html>"""
    result = response(200, page, "text/html; charset=utf-8")
    result["headers"]["Content-Language"] = language
    return result


def handler(event, context):
    route = event.get("routeKey", "")
    try:
        if route == "POST /student/check":
            return lab_check(event)
        if route == "GET /checks":
            return checks_page()
        if route in {"POST /portal/check", "GET /portal/me", "POST /portal/link"}:
            return portal(event)
        if route == "POST /register":
            return register(event)
        if route == "POST /status":
            return registration_status(event)
        if route == "POST /link-email":
            return link_email(event)
        if route == "POST /submit":
            return submit(event)
        if route == "POST /admin/session":
            return create_session(event)
        if route == "POST /student/session":
            return create_student_session(event)
        if route == "GET /student/progress":
            return dashboard(event, personal=True)
        if route == "GET /dashboard":
            return dashboard(event)
        if route == "GET /health":
            return response(200, {"ok": True})
        return response(404, {"error": "not found"})
    except Exception as exc:
        print(f"request failed: {type(exc).__name__}: {exc}")
        return response(500, {"error": "internal error"})
