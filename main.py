import os
from datetime import datetime
from dotenv import load_dotenv

from jira_client import JiraClient
from export_pdf import export_to_pdf
from config import PROJECTS, JQL_CURRENT_SPRINT, JQL_FUTURE_SPRINTS, JQL_BACKLOG, JQL_NO_SPRINT, JQL_CLOSED


def main():
    """Головна функція"""
    print("=" * 70)
    print("ЕКСПОРТ ДАНИХ З JIRA - РОЗШИРЕНИЙ ЗВІТ")
    print("=" * 70)
    
    load_dotenv()
    
    JIRA_URL = os.getenv('JIRA_URL', 'https://tsumua.atlassian.net')
    EMAIL = os.getenv('JIRA_EMAIL')
    API_TOKEN = os.getenv('JIRA_API_TOKEN')
    
    if not EMAIL or not API_TOKEN:
        print("❌ ПОМИЛКА: Не знайдено EMAIL або API_TOKEN у .env файлі!")
        return
    
    client = JiraClient(JIRA_URL, EMAIL, API_TOKEN)
    
    if not client.test_connection():
        print("\n⚠ Не вдалося підключитися до Jira. Перевірте налаштування.")
        return
    
    print("\n" + "=" * 70)
    client.get_projects()
    
    all_data = {
        'current_sprint': {},
        'incomplete': {}
    }
    
    print("\n" + "=" * 70)
    print("Збір даних по проектам...")
    print("=" * 70)
    
    for project in PROJECTS:
        project_key = project['key']
        project_name = project['name']
        has_sprints = project.get('has_sprints', True)
        is_detailed = project.get('detailed', False)
        
        print(f"\n📊 Проект: {project_name} ({project_key})")
        
        if has_sprints:
            print(f"  → Завантаження задач поточного спринту...")
            jql = JQL_CURRENT_SPRINT.format(project_key=project_key)
        else:
            print(f"  → Завантаження незакритих задач...")
            jql = JQL_NO_SPRINT.format(project_key=project_key)
        
        sprint_issues = client.search_issues(jql, max_results=1000)
        
        if sprint_issues:
            all_data['current_sprint'][project_key] = {
                'issues': sprint_issues,
                'name': project_name,
                'detailed': is_detailed
            }
            print(f"  ✓ Знайдено {len(sprint_issues)} незакритих задач")
        else:
            print(f"  - Немає незакритих задач")
        
        if not has_sprints:
            jql_closed = JQL_CLOSED.format(project_key=project_key)
            closed_count = client.count_issues(jql_closed)
            if closed_count > 0:
                print(f"  ℹ️ Закритих задач: {closed_count} (не експортуються)")
        
        if is_detailed:
            incomplete_issues = []
            
            print(f"  → Завантаження задач з майбутніх спринтів...")
            jql = JQL_FUTURE_SPRINTS.format(project_key=project_key)
            future_issues = client.search_issues(jql, max_results=500)
            if future_issues:
                incomplete_issues.extend(future_issues)
                print(f"  ✓ Майбутні спринти: {len(future_issues)} задач")
            else:
                print(f"  - Немає задач у майбутніх спринтах")
            
            print(f"  → Завантаження задач з Backlog...")
            jql = JQL_BACKLOG.format(project_key=project_key)
            backlog_issues = client.search_issues(jql, max_results=500)
            if backlog_issues:
                incomplete_issues.extend(backlog_issues)
                print(f"  ✓ Backlog: {len(backlog_issues)} задач")
            else:
                print(f"  - Немає задач у Backlog")
            
            if incomplete_issues:
                all_data['incomplete'][project_key] = {
                    'issues': incomplete_issues,
                    'name': project_name,
                    'detailed': is_detailed
                }
                print(f"  📊 Всього незавершених: {len(incomplete_issues)} задач")
            else:
                print(f"  - Немає незавершених задач")
    
    has_data = any(all_data['current_sprint'].values()) or any(all_data['incomplete'].values())
    
    if has_data:
        print("\n" + "=" * 70)
        print("Експорт даних...")
        print("=" * 70)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        pdf_filename = f"jira_report_{timestamp}.pdf"
        print(f"\n📄 Створення PDF звіту...")
        export_to_pdf(all_data, pdf_filename)
        
        print("\n" + "=" * 70)
        print("✅ ЕКСПОРТ ЗАВЕРШЕНО!")
        print("=" * 70)
        print(f"\nСтворено файли:")
        print(f"  📄 {pdf_filename} - повний звіт з аналітикою")
    else:
        print("\n⚠ Немає задач для експорту")


if __name__ == "__main__":
    main()

