# SafeSite-Checker
SafeSite Checker looks at one web page and shows a simple report.
It does not prove that an entire website is safe.

## How to use it on Windows

1. Install Python.
2. Open PowerShell or Command Prompt in this folder.
3. Install the required packages:

   py -m pip install -r requirements.txt

4. Start the program:

   py safe_site_checker_gui.py

5. Enter a website address and click “Analyze website.”

## Three Python libraries used

### Requests
Requests asks the website for one page and receives its response.
The program uses `requests.get(url, timeout=10)` to request the page and avoid waiting forever.

### Beautiful Soup
Beautiful Soup helps Python search the page’s HTML. The program uses it to find password fields and script links.

Example: `page.find_all("input", {"type": "password"})`

### urllib.parse
`urllib.parse` comes with Python. It helps the program examine website addresses and complete partial links. The program uses it to check whether the final address uses HTTPS and to complete script links.

## Important limits

The checker reports information from one page response. It does not log in, enter passwords, show cookie values, bypass a website’s refusal, or prove that a website is safe.

