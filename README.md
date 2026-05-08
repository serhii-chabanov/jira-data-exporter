# Jira Data Exporter

A Python-based utility to extract data from Jira via the REST API. This tool allows you to execute JQL (Jira Query Language) queries and export the results into structured CSV or JSON formats for reporting and analysis.

## 🚀 Features

- **JQL Integration**: Use any valid Jira Query Language string to filter data.
- **Multi-format Export**: Supports both CSV and JSON output.
- **Secure Authentication**: Uses Atlassian API Tokens and environment variables.
- **Auto-logging**: Tracks the extraction process and lists available projects.

---

## 🛠 Setup & Installation

### 1. Generate Atlassian API Token
To interact with the Jira API, you must use an API token:
1. Log in to your Atlassian account and go to [API Tokens](https://id.atlassian.com/manage-profile/security/api-tokens).
2. Click **Create API token**.
3. Give it a descriptive label (e.g., `Jira-Export-Script`).
4. **Copy the token immediately**; it will not be shown again.

### 2. Clone and Install Dependencies
Ensure you have Python 3.8+ installed.

```bash
# Clone the repository
git clone [https://github.com/serhii-chabanov/jira-data-exporter.git](https://github.com/serhii-chabanov/jira-data-exporter.git)
cd jira-data-exporter

# Install required packages
pip install -r requirements.txt
```

### 3. ConfigurationFor security, this project uses environment variables. Create a .env file in the root directory:

```bash
JIRA_URL=[https://your-domain.atlassian.net](https://your-domain.atlassian.net)
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-api-token-here
```