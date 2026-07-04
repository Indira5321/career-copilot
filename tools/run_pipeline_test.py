import json
import urllib.request
import urllib.error
try:
    import requests
except Exception:
    requests = None

def run_test():
    url = 'http://localhost:8000/api/pipeline'
    # send as form-encoded to satisfy FastAPI Form param
    form = urllib.parse.urlencode({
        'resume_text': 'I am a data analyst with 5 years of experience in Python, SQL, and Tableau.',
        'target_role': 'Data Analyst'
    }).encode('utf-8')
    req = urllib.request.Request(url, data=form, headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode('utf-8')
            print(body)
    except urllib.error.HTTPError as e:
        err = e.read().decode('utf-8', errors='ignore')
        print(f'HTTPError {e.code}: {err}')
    except Exception as e:
        print(f'Error: {e}')
    # Use multipart/form-data so UploadFile/Form fields are accepted
    if requests:
        files = {
            'resume_text': (None, 'I am a data analyst with 5 years of experience in Python, SQL, and Tableau.'),
            'target_role': (None, 'Data Analyst')
        }
        try:
            r = requests.post(url, files=files, timeout=60)
            print(r.status_code)
            print(r.text)
        except requests.exceptions.RequestException as e:
            print(f'Requests error: {e}')
    else:
        # Fallback to urllib: build a simple multipart message
        boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
        CRLF = '\r\n'
        parts = []
        parts.append('--' + boundary)
        parts.append('Content-Disposition: form-data; name="resume_text"')
        parts.append('')
        parts.append('I am a data analyst with 5 years of experience in Python, SQL, and Tableau.')
        parts.append('--' + boundary)
        parts.append('Content-Disposition: form-data; name="target_role"')
        parts.append('')
        parts.append('Data Analyst')
        parts.append('--' + boundary + '--')
        body = CRLF.join(parts).encode('utf-8')
        req = urllib.request.Request(url, data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read().decode('utf-8')
                print(body)
        except urllib.error.HTTPError as e:
            err = e.read().decode('utf-8', errors='ignore')
            print(f'HTTPError {e.code}: {err}')
        except Exception as e:
            print(f'Error: {e}')

if __name__ == '__main__':
    run_test()
