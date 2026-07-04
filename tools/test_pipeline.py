import urllib.request, json

data = json.dumps({
    'resume_text': 'I am a data analyst with 5 years of experience in Python, SQL, and Tableau.',
    'target_role': 'Data Analyst'
}).encode('utf-8')

req = urllib.request.Request('http://localhost:8000/api/pipeline', data=data, headers={'Content-Type': 'application/json'})
try:
    with urllib.request.urlopen(req, timeout=120) as resp:
        print('STATUS', resp.status)
        print(resp.read().decode('utf-8'))
except Exception as e:
    print('ERROR', e)
