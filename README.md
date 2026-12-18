<h1 align="center">⚽ Yashvir Gaming Football Ticket Tracker (v2.0)</h1>

<p align="center">
  A sleek, dark-themed desktop GUI to track <strong>Totelepep.mu</strong> football betting tickets in real time — built with <strong>PySide6</strong> and compiled with <strong>Nuitka</strong>.
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-2.0.0-7c5cff?style=flat-square">
  <img alt="Platform" src="https://img.shields.io/badge/platform-Windows-blue?style=flat-square">
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-yellow?style=flat-square">
  <img alt="Framework" src="https://img.shields.io/badge/GUI-PySide6-7c5cff?style=flat-square">
  <img alt="Compiler" src="https://img.shields.io/badge/build-Nuitka%204.1.3-orange?style=flat-square">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green?style=flat-square">
</p>

---

<h2>🆕 What's New in v2.0</h2>

<ul>
  <li>🔄 <strong>Live Auto-Refresh</strong> — polls every 2 minutes with a countdown timer and automatically stops once the ticket is settled (<code>WINNER</code> or <code>LOSER</code>)</li>
  <li>📊 <strong>Live Progress Bar &amp; Counter</strong> — instant <code>WIN / LOS / UND</code> summary strip and visual settlement bar</li>
  <li>📈 <strong>Remaining Odds Calculator</strong> — multiplies the odds of all pending (<code>UND</code>) legs automatically</li>
  <li>🔎 <strong>Smart Table Filters</strong> — one-click filter buttons for <code>All</code>, <code>Pending (UND)</code>, <code>Won (WIN)</code>, and <code>Lost (LOS)</code></li>
  <li>🗂️ <strong>Ticket History (<code>Tickets.txt</code>)</strong> — automatically saves and reloads your recent tickets in a quick-pick dropdown</li>
  <li>🔔 <strong>Sound Alerts</strong> — plays a subtle alert chime when a leg flips status during auto-refresh</li>
  <li>📺 <strong>Watch Live / Highlights Button</strong> — opens your configured league or highlights website directly in the user's default browser (no bloated embedded Chromium/ffmpeg)</li>
  <li>📋 <strong>Copy Summary to Clipboard</strong> — export a clean text summary of any ticket for Discord, WhatsApp, or comments</li>
  <li>ℹ️ <strong>About / Credits Tab</strong> — built-in disclaimer, tool description, and clickable links to Yashvir Gaming's GitHub &amp; YouTube</li>
</ul>

---

<h2>📸 Preview</h2>

<p align="center">
  <em>Paste a ticket number, hit Submit, and get a color-coded table of every leg — green for wins, red for losses, yellow for pending.</em>
</p>

<table align="center">
  <tr>
    <td align="center"><b>Status Header &amp; Progress</b></td>
    <td align="center"><b>Leg-by-Leg Table</b></td>
  </tr>
  <tr>
    <td>Shows overall ticket status (WINNER / LOSER / UNDECIDED), WIN/LOS/UND counts, remaining odds multiplier, progress bar, booking ref, and date.</td>
    <td>Every match is broken down with time, cleaned-up match name, market, pick, odds, and result — each row tinted by outcome and filterable.</td>
  </tr>
</table>

---

<img width="886" height="752" alt="image" src="https://github.com/user-attachments/assets/216d1022-cdcb-445c-b102-a07d2b7fb4e9" />

---

<h2>🛠️ Tech Stack</h2>

<table>
  <tr><th>Component</th><th>Library / Tool</th></tr>
  <tr><td>GUI Framework</td><td><a href="https://doc.qt.io/qtforpython/">PySide6</a></td></tr>
  <tr><td>HTTP Requests</td><td><a href="https://docs.python-requests.org/">requests</a></td></tr>
  <tr><td>Threading &amp; Timers</td><td>PySide6 <code>QThread</code> &amp; <code>QTimer</code> (built-in)</td></tr>
  <tr><td>Executable Build</td><td><a href="https://nuitka.net/">Nuitka 4.1.3</a> (MSVC, GUI mode)</td></tr>
</table>

---

<h2>📦 Installation &amp; Running from Source</h2>

<h3>1. Clone the repository</h3>

<pre><code>git clone https://github.com/YashvirGaming/Totelepep.mu-Ticket-Checker.git
cd Totelepep.mu-Ticket-Checker
</code></pre>

<h3>2. Install dependencies</h3>

<pre><code>pip install -r requirements.txt
</code></pre>

<p><strong>requirements.txt</strong></p>

<pre><code>PySide6
requests
</code></pre>

<h3>3. Customize the Live / Highlights URL</h3>

<p>Open <code>ticket_checker.py</code> and replace line 18 with your preferred official league or highlights website:</p>

<pre><code>LIVE_URL = "https://put-your-website-here.com"
</code></pre>

<h3>4. Run the app</h3>

<pre><code>python ticket_checker.py
</code></pre>

---

<h2>🏗️ Building the Standalone EXE (Nuitka)</h2>

<p>Run <code>NuitkaBuilder.bat</code> to compile a lightweight, console-free Windows executable:</p>

<pre><code>@echo off
python -m nuitka ^
  --standalone ^
  --onefile ^
  --jobs=8 ^
  --lto=yes ^
  --enable-plugin=pyside6 ^
  --windows-console-mode=disable ^
  --windows-icon-from-ico=icon.ico ^
  --include-module=requests ^
  --include-module=webbrowser ^
  --output-filename=YashvirGaming_Football_Ticket_Tracker.exe ^
  --remove-output ^
  ticket_checker.py
</code></pre>

---

<h2>🚀 Usage</h2>

<ol>
  <li>Launch the app</li>
  <li>Paste your ticket number into the input box (e.g. <code>AFF-8720304</code>) or pick a recent ticket from the dropdown</li>
  <li>Click <strong>Submit</strong> or press <kbd>Enter</kbd></li>
  <li>Optional: check <strong>Auto-refresh every 2 min</strong> to track live games hands-free</li>
  <li>Use the filter buttons (<strong>All / Pending / Won / Lost</strong>) to focus on active legs</li>
</ol>

---

<h2>📁 Project Structure</h2>

<pre><code>Totelepep.mu-ticket-checker/
├── ticket_checker.py     # Main application (GUI + logic + About tab)
├── requirements.txt      # Python dependencies
├── Launcher.bat          # Quick source launcher
├── NuitkaBuilder.bat     # Nuitka 4.1.3 standalone GUI builder
├── icon.ico              # Application icon
├── Tickets.txt           # Auto-saved ticket history
└── README.md             # You are here
</code></pre>

---

<h2>🔌 API Reference</h2>

<p>This app queries Totelepep.mu's internal ticket-status endpoint:</p>

<table>
  <tr><th>Field</th><th>Value</th></tr>
  <tr><td>Endpoint</td><td><code>POST https://www.totelepep.mu/WebApi/GetTicketStatus</code></td></tr>
  <tr><td>Content-Type</td><td><code>application/x-www-form-urlencoded; charset=UTF-8</code></td></tr>
  <tr><td>Payload</td><td><code>TicketNumber={TICKET_ID}</code></td></tr>
</table>

<p><strong>Response fields used:</strong></p>

<table>
  <tr><th>JSON Path</th><th>Displayed As</th></tr>
  <tr><td><code>transaction.status</code></td><td>Overall ticket status header</td></tr>
  <tr><td><code>transaction.bookingRef</code></td><td>Reference label</td></tr>
  <tr><td><code>transaction.bookingDate</code></td><td>Booked date label</td></tr>
  <tr><td><code>transaction.bets[].competitionName</code></td><td>Match column (cleaned + outcome parsed)</td></tr>
  <tr><td><code>transaction.bets[].marketCode</code></td><td>Market column</td></tr>
  <tr><td><code>transaction.bets[].optionName</code></td><td>Pick column</td></tr>
  <tr><td><code>transaction.bets[].optionOdd</code></td><td>Odds column &amp; remaining odds multiplier</td></tr>
  <tr><td><code>transaction.bets[].betTime</code></td><td>Time column</td></tr>
</table>

---

<h2>🎨 Color Legend</h2>

<table>
  <tr>
    <td>🟩</td><td><strong>WIN</strong></td><td>Leg won</td>
  </tr>
  <tr>
    <td>🟥</td><td><strong>LOS</strong></td><td>Leg lost</td>
  </tr>
  <tr>
    <td>🟨</td><td><strong>UND</strong></td><td>Leg undecided / pending</td>
  </tr>
</table>

---

<h2>🗺️ Roadmap</h2>

<ul>
  <li>[x] Summary row (total won / lost / pending count)</li>
  <li>[x] Auto-refresh for pending tickets</li>
  <li>[x] Ticket history loaded from <code>Tickets.txt</code></li>
  <li>[x] Remaining odds multiplier &amp; progress bar</li>
  <li>[x] Copy ticket summary to clipboard</li>
  <li>[x] About / Credits tab with disclaimer</li>
  <li>[ ] Export results to CSV</li>
  <li>[ ] Multi-ticket batch lookup dashboard</li>
  <li>[ ] Light theme toggle</li>
</ul>

---

<h2>⚠️ Disclaimer</h2>

<p>
This tool is an independent personal project created by <strong>Yashvir Gaming</strong> and is intended for
personal, informational use only — checking the status of your own tickets. It is <strong>NOT affiliated with,
endorsed by, sponsored by, or officially connected to Totelepep.mu</strong>. Use responsibly and in accordance
with the website's terms of service.
</p>

---

<h2>👨‍💻 Credits &amp; License</h2>

<p align="center">
  Created by <strong><a href="https://github.com/YashvirGaming">Yashvir Gaming</a></strong> •
  <a href="https://www.youtube.com/@Ishowspeed">YouTube</a><br/>
  Distributed under the MIT License. See <code>LICENSE</code> for more information.
</p>

<p align="center">Built with 🖤 using PySide6</p>
