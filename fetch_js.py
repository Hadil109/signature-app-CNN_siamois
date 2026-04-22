import requests

response = requests.get('http://localhost:5000/static/js/main.js')
print('=== main.js CONTENT ===')
print(response.text)
