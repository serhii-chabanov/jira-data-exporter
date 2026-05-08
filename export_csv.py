import csv
from utils import extract_description_text, get_epic_name


def export_to_csv(issues, filename="jira_export.csv"):

    if not issues:
        print("Немає задач для експорту")
        return
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
            fieldnames = [
                'Код', 'Назва', 'Епік', 'Статус', 'Опис',
                'Кому назначена', 'Пріоритет'
            ]
            
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for issue in issues:
                fields = issue.get('fields', {})
                epic = get_epic_name(fields)
                description = extract_description_text(fields.get('description'))
                
                row = {
                    'Код': issue.get('key', ''),
                    'Назва': fields.get('summary', ''),
                    'Епік': epic,
                    'Статус': fields.get('status', {}).get('name', ''),
                    'Опис': description,
                    'Кому назначена': fields.get('assignee', {}).get('displayName', '') if fields.get('assignee') else 'Не призначено',
                    'Пріоритет': fields.get('priority', {}).get('name', '') if fields.get('priority') else '-'
                }
                
                writer.writerow(row)
        
        print(f"✓ CSV експортовано: {filename} ({len(issues)} задач)")
    except Exception as e:
        print(f"Помилка експорту CSV: {e}")
        import traceback
        traceback.print_exc()

