import requests
from requests.auth import HTTPBasicAuth

class JiraClient:
    def __init__(self, jira_url, email, api_token):
        self.jira_url = jira_url.rstrip('/')
        self.auth = HTTPBasicAuth(email, api_token)
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
    
    def test_connection(self):
        try:
            url = f"{self.jira_url}/rest/api/3/myself"
            response = requests.get(url, auth=self.auth, headers=self.headers)
            
            if response.status_code == 200:
                user_data = response.json()
                print(f"✓ Підключення успішне! Ви увійшли як: {user_data.get('displayName')}")
                return True
            else:
                print(f"✗ Помилка підключення: {response.status_code}")
                print(response.text)
                return False
        except Exception as e:
            print(f"✗ Помилка: {e}")
            return False
    
    def get_projects(self):
        try:
            url = f"{self.jira_url}/rest/api/3/project"
            response = requests.get(url, auth=self.auth, headers=self.headers)
            
            if response.status_code == 200:
                projects = response.json()
                print(f"\nЗнайдено проектів: {len(projects)}")
                for project in projects:
                    print(f"  - {project['key']}: {project['name']}")
                return projects
            else:
                print(f"Помилка отримання проектів: {response.status_code}")
                return []
        except Exception as e:
            print(f"Помилка: {e}")
            return []
    
    def count_issues(self, jql):
        try:
            url = f"{self.jira_url}/rest/api/3/search/jql"
            params = {
                "jql": jql,
                "maxResults": 0,
                "fields": "summary" 
            }
            
            response = requests.get(url, params=params, auth=self.auth)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('total', 0)
            else:
                return 0
        except Exception as e:
            print(f"Помилка підрахунку: {e}")
            return 0
    
    def search_issues(self, jql, max_results=1000):
        try:
            url = f"{self.jira_url}/rest/api/3/search/jql"
            all_issues = []
            start_at = 0
            
            while True:
                params = {
                    "jql": jql,
                    "maxResults": min(max_results - len(all_issues), 100),
                    "startAt": start_at,
                    "fields": "*all"
                }
                
                response = requests.get(
                    url,
                    auth=self.auth,
                    headers=self.headers,
                    params=params
                )
                
                if response.status_code == 200:
                    data = response.json()
                    issues = data.get('issues', data.get('values', []))
                    all_issues.extend(issues)
                    
                    total = data.get('total', data.get('size', len(all_issues)))
                    is_last = data.get('isLast', len(issues) < params['maxResults'])
                    
                    if is_last or len(issues) == 0 or len(all_issues) >= max_results:
                        break
                    
                    start_at += len(issues)
                else:
                    print(f"Помилка пошуку: {response.status_code}")
                    print(response.text)
                    break
            
            return all_issues
        except Exception as e:
            print(f"Помилка: {e}")
            import traceback
            traceback.print_exc()
            return []

