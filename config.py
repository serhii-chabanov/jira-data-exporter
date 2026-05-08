
COLORS = {
    'background': '#FCF9EA',           
    'good_accent': '#BADFDB',          
    'bad_accent': '#FFA4A4',           
    'borders': '#44444E',              
    'text': '#37353E',                 
    'header_bg': '#37353E',            
    'header_text': '#FCF9EA',          
    'warning': '#FFE4A0',              
    'medium': '#FFD4A3',               
}

PROJECTS = [
    {'key': 'TEAM1C', 'name': 'Team 1С', 'has_sprints': True, 'detailed': True},
    {'key': 'S1C', 'name': '1C Support', 'has_sprints': False, 'detailed': False},
    {'key': 'SI', 'name': 'Site inhouse', 'has_sprints': False, 'detailed': False},
    {'key': 'AI', 'name': 'AI', 'has_sprints': False, 'detailed': False}, 
]

JQL_CURRENT_SPRINT = "project = {project_key} AND sprint in openSprints() ORDER BY assignee ASC, priority DESC"

JQL_NO_SPRINT = "project = {project_key} AND status NOT IN (Done, Closed, 'В продуктиві', Завершено, Completed) ORDER BY assignee ASC, priority DESC"

JQL_CLOSED = "project = {project_key} AND status IN (Done, Closed, 'В продуктиві', Завершено, Completed) ORDER BY created DESC"

JQL_FUTURE_SPRINTS = "project = {project_key} AND sprint in futureSprints() AND status NOT IN (Done, Closed, 'В продуктиві', Завершено, Completed) ORDER BY assignee ASC, priority DESC"

JQL_BACKLOG = "project = {project_key} AND sprint is EMPTY AND status NOT IN (Done, Closed, 'В продуктиві', Завершено, Completed) ORDER BY assignee ASC, priority DESC"

DONE_STATUSES = ['Done', 'Closed', 'Виконано', 'Закрито', 'В продуктиві', 'Завершено', 'Completed']
IN_PROGRESS_STATUSES = ['In Progress', 'В роботі', 'На розгляді', 'In Review', 'Testing', 'Тестування']

PRIORITY_COLORS = {
    'Highest': 'bad_accent',
    'High': 'medium',
    'Medium': 'warning',
    'Low': 'background',
    'Lowest': 'background',
    'Найвищий': 'bad_accent',
    'Високий': 'medium',
    'Середній': 'warning',
    'Низький': 'background',
}

