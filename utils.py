from config import DONE_STATUSES, IN_PROGRESS_STATUSES

def extract_description_text(description_obj):
    """Витягує текст з об'єкта description (Atlassian Document Format)"""
    if not description_obj:
        return ''
    
    if isinstance(description_obj, str):
        return description_obj
    
    if isinstance(description_obj, dict):
        content = description_obj.get('content', [])
        text_parts = []
        
        for block in content:
            if block.get('type') == 'paragraph':
                para_content = block.get('content', [])
                for item in para_content:
                    if item.get('type') == 'text':
                        text_parts.append(item.get('text', ''))
            elif block.get('type') == 'text':
                text_parts.append(block.get('text', ''))
        
        return ' '.join(text_parts)
    
    return str(description_obj)


def get_epic_name(fields):
    """Витягує назву Epic з полів задачі"""
    epic = ''
    if fields.get('parent'):
        epic = fields['parent'].get('fields', {}).get('summary', '')
        if not epic:
            epic = fields['parent'].get('key', '')
    elif fields.get('customfield_10008'):
        epic = fields.get('customfield_10008', '')
    elif fields.get('customfield_10014'):
        epic = fields.get('customfield_10014', '')
    return epic


def is_done(status_name):
    """Перевіряє чи задача виконана"""
    return status_name in DONE_STATUSES


def calculate_analytics(issues):
    """
    Розраховує аналітику по задачам
    
    Returns:
        dict з аналітикою
    """
    total = len(issues)
    if total == 0:
        return {
            'total': 0,
            'done': 0,
            'in_progress': 0,
            'todo': 0,
            'by_assignee': {},
            'by_priority': {},
            'completion_rate': 0
        }
    
    done_count = 0
    in_progress_count = 0
    todo_count = 0
    by_assignee = {}
    by_priority = {}
    
    for issue in issues:
        fields = issue.get('fields', {})
        status = fields.get('status', {}).get('name', '')
        assignee = fields.get('assignee', {}).get('displayName', 'Не призначено') if fields.get('assignee') else 'Не призначено'
        priority = fields.get('priority', {}).get('name', '-') if fields.get('priority') else '-'
        
        if is_done(status):
            done_count += 1
        elif status in IN_PROGRESS_STATUSES or 'Progress' in status or 'виконанні' in status.lower() or 'Review' in status or 'Testing' in status:
            in_progress_count += 1
        else:
            todo_count += 1
        
        if assignee not in by_assignee:
            by_assignee[assignee] = {'total': 0, 'done': 0}
        by_assignee[assignee]['total'] += 1
        if is_done(status):
            by_assignee[assignee]['done'] += 1
        
        by_priority[priority] = by_priority.get(priority, 0) + 1
    
    completion_rate = (done_count / total * 100) if total > 0 else 0
    
    return {
        'total': total,
        'done': done_count,
        'in_progress': in_progress_count,
        'todo': todo_count,
        'by_assignee': by_assignee,
        'by_priority': by_priority,
        'completion_rate': completion_rate
    }

