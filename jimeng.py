#!/usr/bin/env python3
"""
火山引擎即梦文生图3.1 API 调用
"""
import os
import sys
import json
import time
import hashlib
import hmac
import requests
import datetime
from datetime import timezone


# 配置
API_HOST = "visual.volcengineapi.com"
REGION = "cn-north-1"
SERVICE = "cv"


def get_credentials():
    """获取凭据，支持环境变量或配置文件"""
    access_key = os.environ.get("VOLC_ACCESSKEY", "")
    secret_key = os.environ.get("VOLC_SECRETKEY", "")
    
    # 尝试从配置文件读取
    if not access_key or not secret_key:
        cred_path = os.path.expanduser("~/.volc/credentials")
        if os.path.exists(cred_path):
            with open(cred_path) as f:
                for line in f:
                    if line.startswith("access_key_id"):
                        access_key = line.split("=")[1].strip()
                    elif line.startswith("secret_access_key"):
                        secret_key = line.split("=")[1].strip()
    
    return access_key, secret_key


def sign(key, msg):
    return hmac.new(key, msg.encode('utf-8'), hashlib.sha256).digest()


def get_signature_key(secret_key, dateStamp, regionName, serviceName):
    kDate = sign(secret_key.encode('utf-8'), dateStamp)
    kRegion = sign(kDate, regionName)
    kService = sign(kRegion, serviceName)
    kSigning = sign(kService, 'request')
    return kSigning


def format_query(parameters):
    items = []
    for key in sorted(parameters):
        value = parameters[key]
        value = value.replace('+', '%20')
        items.append(f"{key}={value}")
    return '&'.join(items)


def sign_v4_request(access_key, secret_key, service, req_query, req_body):
    if access_key is None or secret_key is None:
        print('No access key is available.')
        print('请配置 VOLC_ACCESSKEY 和 VOLC_SECRETKEY 环境变量')
        print('或创建 ~/.volc/credentials 文件')
        sys.exit(1)

    t = datetime.datetime.now(timezone.utc)
    current_date = t.strftime('%Y%m%dT%H%M%SZ')
    datestamp = t.strftime('%Y%m%d')

    canonical_uri = '/'
    canonical_querystring = req_query
    signed_headers = 'content-type;host;x-content-sha256;x-date'
    payload_hash = hashlib.sha256(req_body.encode('utf-8')).hexdigest()
    content_type = 'application/json'

    canonical_headers = f'content-type:{content_type}\nhost:{API_HOST}\nx-content-sha256:{payload_hash}\nx-date:{current_date}\n'
    canonical_request = f"POST\n{canonical_uri}\n{canonical_querystring}\n{canonical_headers}\n{signed_headers}\n{payload_hash}"

    algorithm = 'HMAC-SHA256'
    credential_scope = f"{datestamp}/{REGION}/{SERVICE}/request"
    string_to_sign = f"{algorithm}\n{current_date}\n{credential_scope}\n{hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()}"

    signing_key = get_signature_key(secret_key, datestamp, REGION, SERVICE)
    signature = hmac.new(signing_key, string_to_sign.encode('utf-8'), hashlib.sha256).hexdigest()

    authorization_header = f"{algorithm} Credential={access_key}/{credential_scope}, SignedHeaders={signed_headers}, Signature={signature}"

    headers = {
        'X-Date': current_date,
        'Authorization': authorization_header,
        'X-Content-Sha256': payload_hash,
        'Content-Type': content_type
    }

    request_url = f"https://{API_HOST}/?{canonical_querystring}"

    return request_url, headers


def call_api(action, payload=None):
    access_key, secret_key = get_credentials()
    
    if not access_key or not secret_key:
        return {"error": "请配置 VOLC_ACCESSKEY 和 VOLC_SECRETKEY 环境变量，或创建 ~/.volc/credentials 文件"}
    
    query_params = {
        'Action': action,
        'Version': '2022-08-31',
    }
    formatted_query = format_query(query_params)
    
    body = json.dumps(payload) if payload else "{}"
    
    url, headers = sign_v4_request(access_key, secret_key, SERVICE, formatted_query, body)
    
    try:
        resp = requests.post(url, headers=headers, data=body, timeout=60)
        return resp.json()
    except Exception as e:
        return {"error": str(e)}


def generate_image(prompt, ratio="1:1", style=None):
    """生成图片 - 使用CVProcess接口"""
    req_id = f"img_{int(time.time() * 1000)}"
    
    # 使用正确的req_key
    payload = {
        "req_key": "jimeng_t2i_v31",  # 文生图3.1
        "prompt": prompt,
        "ratio": ratio,
        "reqid": req_id,
    }
    
    if style:
        payload["style"] = style
    
    print(f"🎨 正在生成图片: {prompt[:50]}...")
    if len(prompt) > 50:
        print(f"   (完整提示词: {prompt})")
    
    # 使用CVProcess接口
    result = call_api("CVProcess", payload)
    
    if "error" in result:
        return result
    
    # 检查错误码 - 10000 是成功
    if result.get("status") and result.get("status") != 10000:
        return {"error": f"生成失败: {result.get('message', '未知错误')}"}
    
    if result.get("ResponseMetadata", {}).get("Error"):
        err = result["ResponseMetadata"]["Error"]
        return {"error": f"提交失败: {err.get('Code', 'N/A')} - {err.get('Message', 'Unknown')}"}
    
    # 提取图片URL - 支持多种返回格式
    image_url = None
    
    # 格式1: image_urls 数组 (即梦3.1)
    if result.get("data", {}).get("image_urls"):
        image_urls = result["data"]["image_urls"]
        if image_urls:
            image_url = image_urls[0]
    
    # 格式2: ImageUrl
    if not image_url:
        image_url = result.get("Result", {}).get("ImageUrl")
    
    if image_url:
        print(f"✅ 生成完成!")
        return {"success": True, "image_url": image_url}
    
    return {"error": f"未获取到图片URL: {result}"}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python jimeng.py <提示词> [比例]")
        print("示例: python jimeng.py '一只可爱的橘猫' 1:1")
        print("支持的尺寸: 1:1, 16:9, 9:16, 3:4, 4:3")
        print("")
        print("请先配置AK/SK:")
        print("  方式一: export VOLC_ACCESSKEY=你的AK && export VOLC_SECRETKEY=你的SK")
        print("  方式二: 创建 ~/.volc/credentials 文件")
        print("  参考 credentials.example 文件格式")
        sys.exit(1)
    
    prompt = sys.argv[1]
    ratio = sys.argv[2] if len(sys.argv) > 2 else "1:1"
    
    result = generate_image(prompt, ratio)
    
    if "error" in result:
        print(f"❌ {result['error']}")
        sys.exit(1)
    else:
        print(f"\n🖼️ 生成成功!")
        print(f"🔗 {result['image_url']}")
