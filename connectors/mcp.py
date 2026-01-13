import requests

def check_mcp(cfg):
    """Placeholder MCP server/agent check. Expects host, port, api_key."""
    host = cfg.get('host')
    port = cfg.get('port')
    api_key = cfg.get('api_key')
    if not host:
        return {'status': 'not_configured'}

    url = f"http://{host}:{port}/health" if port else f"http://{host}/health"
    try:
        headers = {'Authorization': f'Bearer {api_key}'} if api_key else {}
        r = requests.get(url, headers=headers, timeout=5, verify=False)  # Disable SSL verification for dev
        return {'status_code': r.status_code, 'ok': r.ok, 'text': r.text[:100]}
    except Exception as e:
        return {'status': 'error', 'error': str(e)}
