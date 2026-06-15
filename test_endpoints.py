import sys, json, urllib.request, urllib.error
import os

base_url = 'http://localhost:8000'

endpoints = [
    # GET
    ('GET', '/products'),
    ('GET', '/users'),
    ('GET', '/carts'),
    ('GET', '/missions'),
    ('GET', '/missions/housewarming_ceremony'),
    ('GET', '/missions/housewarming_ceremony/requirements'),
    ('GET', '/relationships'),
    ('GET', '/memory/active/test_user_001'),
    ('GET', '/memory/history/test_user_001'),
    ('GET', '/adaptive/profile'),
    ('GET', '/simulator/probability'),
    ('GET', '/mission/debug'),
    ('GET', '/agents/debug/mission-detection-health'),
    ('GET', '/agents/debug/mission-detection-validation'),
    ('GET', '/agents/mission-detection/metrics'),
    ('GET', '/agents/mission-detection/benchmark'),
    ('GET', '/engines/cart-generation/benchmark'),
    ('GET', '/engines/cart-generation/debug/housewarming_ceremony'),
    ('GET', '/graph/mission/housewarming_ceremony/visualize'),
    ('GET', '/graph/mission-coverage'),
    ('GET', '/graph/product-coverage'),
    ('GET', '/graph/relationships/audit'),
    ('GET', '/graph/audit'),
    ('GET', '/graph/validate'),
    ('GET', '/graph/health'),
    ('GET', '/graph/quality'),
    ('GET', '/system/readiness'),
    ('GET', '/agents/debug/agent-health'),
    ('GET', '/agents/debug/mission/housewarming_ceremony'),
    ('GET', '/agents/graph/mission/housewarming_ceremony'),
    ('GET', '/agents/system/status'),
    ('GET', '/admin/data-quality-report'),

    # POST
    ('POST', '/mission/detect', {'query': 'I want to cook chicken biryani for 10 people'}),
    ('POST', '/agents/mission-detection', {'text': 'rice and chicken for dinner', 'user_id': 'u1', 'session_id': 's1'}),
    ('POST', '/agents/mission-detection/test', {'query': 'birthday cake supplies'}),
    ('POST', '/agents/mission-discovery', {'query': 'monthly grocery shopping'}),
    ('POST', '/agents/orchestrator/test', {'query': 'I need to buy rice and chicken'}),
    ('POST', '/agents/verification/test', {'mission_id': 'housewarming_ceremony', 'products': ['rice', 'oil', 'candles']}),
    ('POST', '/agents/risk/test', {'mission_id': 'housewarming_ceremony', 'products': ['rice', 'oil']}),
    ('POST', '/agents/simulator/test', {'mission_id': 'housewarming_ceremony', 'guest_count': 10, 'products': [{'product': 'rice', 'quantity': 2}]}),
    ('POST', '/agents/prevention/test', {'products': ['rice', 'oil']}),
    ('POST', '/agents/memory/test', {'user_id': 'test_user_001'}),
    ('POST', '/agents/adaptive/test', {'user_id': 'test_user_001', 'mission_id': 'housewarming_ceremony', 'mission_category': 'GROCERY', 'cart_size': 5, 'urgency': 'normal'}),
    ('POST', '/agents/mission-copilot', {'mission_id': 'housewarming_ceremony', 'user_id': 'test_user_001', 'cart_products': []}),
    ('POST', '/mission/execute', {'mission_id': 'housewarming_ceremony', 'user_id': 'test_user_001', 'cart_products': []}),
    ('POST', '/orchestrator/outcome-intelligence', {'query': 'I want to cook chicken biryani'}),
    ('POST', '/engines/cart-generation', {'mission_id': 'housewarming_ceremony', 'parameters': {}}),
    ('POST', '/verification/verify', {'mission_id': 'housewarming_ceremony', 'cart_products': ['rice', 'ghee']}),
    ('POST', '/risk/analyze', {'mission_id': 'housewarming_ceremony', 'cart_products': ['rice']}),
    ('POST', '/prevent-checkout', {'mission_id': 'housewarming_ceremony', 'cart_products': ['rice']}),
    ('POST', '/simulator/run', {'mission_id': 'housewarming_ceremony', 'products': [{'product': 'rice', 'quantity': 2}], 'guest_count': 5}),
    ('POST', '/adaptive/analyze', {'user_id': 'u1', 'mission_id': 'housewarming_ceremony', 'mission_category': 'GROCERY', 'cart_size': 3, 'urgency': 'normal'}),
    ('POST', '/memory/track', {'user_id': 'test_user_001', 'mission_id': 'housewarming_ceremony', 'status': 'active', 'products': ['rice']}),
    ('POST', '/workflows/checkout', {'mission_id': 'housewarming_ceremony', 'cart_products': ['rice', 'oil'], 'user_id': 'u1'})
]

md = '| Endpoint | Method | HTTP Status | PASS/FAIL | Root Cause |\n|---|---|---|---|---|\n'
working, broken = 0, 0

for endpoint in endpoints:
    method, path = endpoint[0], endpoint[1]
    body = endpoint[2] if len(endpoint) > 2 else None
    url = base_url + path
    try:
        req = urllib.request.Request(url, method=method)
        if body is not None:
            data = json.dumps(body).encode('utf-8')
            req.add_header('Content-Type', 'application/json')
            req.data = data
        resp = urllib.request.urlopen(req, timeout=30)
        status = resp.getcode()
        md += f'| `{path}` | {method} | {status} | ✅ PASS | OK |\n'
        working += 1
    except urllib.error.HTTPError as e:
        status = e.code
        try:
            err_data = json.loads(e.read().decode('utf-8'))
            cause = err_data.get('error', {}).get('message', err_data.get('detail', str(e)))
        except:
            cause = str(e).replace('|', '-')
        pf = '✅ PASS' if status < 500 and status not in [404, 405] else '❌ FAIL'
        if pf == '✅ PASS': working += 1
        else: broken += 1
        md += f'| `{path}` | {method} | {status} | {pf} | {str(cause).replace("|", "-")} |\n'
    except Exception as e:
        md += f'| `{path}` | {method} | ERR | ❌ FAIL | {str(e).replace("|", "-")} |\n'
        broken += 1

with open('d:/LifeGraph-Integration/reports/backend_endpoint_matrix.md', 'w', encoding='utf-8') as f:
    f.write('# Backend Endpoint Audit Matrix\n\n' + md)

with open('d:/LifeGraph-Integration/reports/endpoint_stats.json', 'w', encoding='utf-8') as f:
    json.dump({'working': working, 'broken': broken, 'total': len(endpoints)}, f)

print(f'Done generating endpoint matrix. Working: {working}, Broken: {broken}')
