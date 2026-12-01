"""
Simple SafeSite Checker - window version
"""

# Tkinter is Python's built-in tool for making simple windows.
import tkinter as tk
from tkinter import ttk, messagebox

# Thread lets the window stay responsive while the website is loading.
import threading

# Requests asks the website for one page.
import requests

# Beautiful Soup searches the page's HTML.
from bs4 import BeautifulSoup

# These tools help check and complete website addresses.
from urllib.parse import urljoin, urlparse


# Analyze one page and return the results as text for the window.
def analyze_website(url):
    # Ask the website for the page and wait no longer than 10 seconds.
    try:
        response = requests.get(url, timeout=10)

        # Stop if the website answered with an error, such as 403.
        response.raise_for_status()

    # Explain when the website did not allow or complete the request.
    except requests.exceptions.HTTPError as error:
        status_code = (
            error.response.status_code
            if error.response is not None
            else "unknown"
        )
        return (
            f"The website replied with an error (status code {status_code}).\n"
            "No page analysis was done. Do not try to bypass the refusal."
        )

    # Explain when the website took too long to answer.
    except requests.exceptions.Timeout:
        return "The website took too long to respond. No analysis was done."

    # Explain other connection problems in simple words.
    except requests.exceptions.RequestException:
        return "The page could not be reached. Check the address or your internet connection."

    # Give the page's HTML to Beautiful Soup so Python can search it.
    page = BeautifulSoup(response.text, "html.parser")

    # Start collecting the report lines that will appear in the window.
    report = [
        f"Page checked: {response.url}",
        "",
        (
            f"Status code: {response.status_code} "
            "(the website's reply; 200 usually means the page loaded)"
        ),
    ]

    # Check whether the final page address uses HTTPS.
    uses_https = urlparse(response.url).scheme == "https"
    report.append(
        "HTTPS connection: "
        + ("Yes" if uses_https else "No")
        + " (HTTPS encrypts information sent between your browser and the site)"
    )

    # Count password fields in the page; the program never enters a password.
    password_fields = page.find_all("input", {"type": "password"})
    report.append(
        f"Password fields found: {len(password_fields)} "
        "(we count them; we do not enter or read passwords)"
    )

    # Find scripts that the page loads using unencrypted HTTP.
    plain_http_scripts = []
    for script in page.find_all("script", src=True):
        script_address = urljoin(response.url, script["src"])
        if urlparse(script_address).scheme == "http":
            plain_http_scripts.append(script_address)

    report.append(
        f"Script files using unencrypted HTTP: {len(plain_http_scripts)}"
    )

    # Count the cookies included in this page response.
    cookies = list(response.cookies)
    report.extend(
        [
            "",
            f"Cookies received with this page response: {len(cookies)}",
        ]
    )

    # Count cookie kinds and privacy-related settings without showing cookie values.
    if cookies:
        session_count = 0
        persistent_count = 0
        secure_count = 0
        http_only_count = 0
        same_site_count = 0

        for cookie in cookies:
            # A cookie without an expiry date is usually a session cookie.
            if cookie.expires is None:
                session_count += 1
            else:
                persistent_count += 1

            # Count helpful cookie settings when they are present.
            if cookie.secure:
                secure_count += 1
            if cookie.has_nonstandard_attr("HttpOnly"):
                http_only_count += 1
            if cookie.get_nonstandard_attr("SameSite") is not None:
                same_site_count += 1

        report.extend(
            [
                f"  Session cookies (usually removed when the browser closes): {session_count}",
                f"  Persistent cookies (have an expiry date): {persistent_count}",
                f"  Marked Secure (sent only over HTTPS): {secure_count} of {len(cookies)}",
                f"  Marked HttpOnly (not readable by page scripts): {http_only_count} of {len(cookies)}",
                f"  Have a SameSite rule (controls some cross-site sending): {same_site_count} of {len(cookies)}",
            ]
        )
    else:
        report.append("  No cookies were included in this page response.")

    # Explain that one response is only a small part of a website.
    report.extend(
        [
            "",
            "Important: These are observations from one page response,",
            "not proof that the whole website is safe.",
            "Other pages or browser actions may use additional cookies.",
        ]
    )

    # Join all report lines into one block of text.
    return "\n".join(report)


# Check the URL and start the page analysis when the user presses the button.
def start_analysis():
    # Read the address and remove spaces at the beginning and end.
    url = url_entry.get().strip()

    # Ask the user to enter something if the box is empty.
    if not url:
        messagebox.showwarning("URL needed", "Enter a website address first.")
        return

    # Add HTTPS when the user leaves out the address type.
    if not url.lower().startswith(("http://", "https://")):
        if "://" in url:
            messagebox.showwarning(
                "Check the address",
                "Use an address that starts with http:// or https://.",
            )
            return
        url = "https://" + url

    # Check that the address contains a website name.
    address_parts = urlparse(url)
    if address_parts.scheme not in ("http", "https") or not address_parts.netloc:
        messagebox.showwarning(
            "Check the address",
            "That does not look like a valid website address.",
        )
        return

    # Disable the button so the user does not start duplicate checks.
    analyze_button.configure(state="disabled")
    status_label.configure(text="Checking one page…", foreground="#355c9a")

    # Clear the old report and show a short message.
    results_box.configure(state="normal")
    results_box.delete("1.0", tk.END)
    results_box.insert(tk.END, "Please wait while the website responds.")
    results_box.configure(state="disabled")

    # Do the internet request in the background so the window can still respond.
    def do_the_check():
        report = analyze_website(url)

        # Ask Tkinter to show the results on the main window safely.
        window.after(0, show_results, report)

    threading.Thread(target=do_the_check, daemon=True).start()


# Put the finished report in the results area and enable the button again.
def show_results(report):
    results_box.configure(state="normal")
    results_box.delete("1.0", tk.END)
    results_box.insert(tk.END, report)
    results_box.configure(state="disabled")
    status_label.configure(text="Check finished.", foreground="#26734d")
    analyze_button.configure(state="normal")


# Create the main application window.
window = tk.Tk()
window.title("SafeSite Checker")
window.geometry("760x680")
window.minsize(600, 540)
window.configure(bg="#eaf4f2")

# Create a white card to hold the page contents.
main_frame = tk.Frame(
    window,
    bg="white",
    highlightbackground="#d4e5e1",
    highlightthickness=1,
)
main_frame.pack(fill="both", expand=True, padx=28, pady=24)

# Add a colored header with the app name and a friendly explanation.
header_frame = tk.Frame(main_frame, bg="#640202", padx=24, pady=20)
header_frame.pack(fill="x")

title_label = tk.Label(
    header_frame,
    text="SafeSite Checker",
    bg="#640202",
    fg="white",
    font=("Arial", 22, "bold"),
)
title_label.pack(anchor="w")

subtitle_label = tk.Label(
    header_frame,
    text="A simple look at what one website page sends back.",
    bg="#640202",
    fg="#e5fffa",
    font=("Arial", 11),
)
subtitle_label.pack(anchor="w", pady=(5, 0))

# Add the main controls and results inside the white card.
body_frame = tk.Frame(main_frame, bg="white", padx=24, pady=22)
body_frame.pack(fill="both", expand=True)

# Add a label and a box for the website address.
url_label = tk.Label(
    body_frame,
    text="Website link",
    bg="white",
    fg="#3b2626",
    font=("Arial", 11, "bold"),
)
url_label.pack(anchor="w")

url_entry = tk.Entry(
    body_frame,
    font=("Arial", 12),
    relief="solid",
    bd=1,
    highlightthickness=1,
    highlightcolor="#640202",
    highlightbackground="#cbd8d6",
)
url_entry.pack(fill="x", pady=(7, 14), ipady=8)
url_entry.insert(0, "https://")

# Add a friendly-colored button to start the check.
analyze_button = tk.Button(
    body_frame,
    text="Analyze website",
    command=start_analysis,
    bg="#640202",
    fg="white",
    activebackground="#640202",
    activeforeground="white",
    font=("Arial", 11, "bold"),
    relief="flat",
    padx=18,
    pady=10,
    cursor="hand2",
)
analyze_button.pack(anchor="w")

# Show whether the checker is ready, working, or finished.
status_label = tk.Label(
    body_frame,
    text="Ready when you are.",
    bg="white",
    fg="#773D3D",
    font=("Arial", 10),
)
status_label.pack(anchor="w", pady=(13, 8))

# Make a softly colored results area with a scrollbar.
results_frame = tk.Frame(
    body_frame,
    bg="#f7faf9",
    highlightbackground="#dce8e5",
    highlightthickness=1,
)
results_frame.pack(fill="both", expand=True)

results_scrollbar = tk.Scrollbar(results_frame)
results_box = tk.Text(
    results_frame,
    wrap="word",
    font=("Arial", 11),
    bg="#f7faf9",
    fg="#3b1414",
    padx=14,
    pady=14,
    relief="flat",
    yscrollcommand=results_scrollbar.set,
)
results_scrollbar.configure(command=results_box.yview)
results_scrollbar.pack(side="right", fill="y")
results_box.pack(side="left", fill="both", expand=True)
results_box.insert(
    tk.END,
    "Your results will appear here after you click “Analyze website.”",
)
results_box.configure(state="disabled")

# Keep the short safety limit visible without crowding the page.
note_label = tk.Label(
    body_frame,
    text="Quick check of one page — not a guarantee of website safety.",
    bg="white",
    fg="#756464",
    font=("Arial", 9),
)
note_label.pack(anchor="w", pady=(10, 0))

# Start listening for clicks and other window acions.
window.mainloop()