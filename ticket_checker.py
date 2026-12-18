import os
import sys
import webbrowser
import requests
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QLabel, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QAbstractItemView, QTabWidget, QCheckBox, QProgressBar,
    QComboBox, QTextBrowser
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QFont, QColor

# ==============================================================================
# CONFIGURATION — Replace the URL below with your official league/highlights site
# ==============================================================================
LIVE_URL = "https://zac21.superabbit77hd.xyz/football.html"
GITHUB_URL = "https://github.com/YashvirGaming"
YOUTUBE_URL = "https://www.youtube.com/@IShowSpeed"
TICKETS_FILE = "Tickets.txt"
APP_VERSION = "2.0.0"

API_URL = "https://www.totelepep.mu/WebApi/GetTicketStatus"

HEADERS = {
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "*/*",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Origin": "https://www.totelepep.mu",
    "Referer": "https://www.totelepep.mu/",
}

STATUS_COLORS = {
    "WINNER": "#2ecc71",
    "LOSER": "#e74c3c",
    "UNDECIDED": "#f1c40f",
}

LEG_COLORS = {
    "WIN": QColor("#1e3d2f"),
    "LOS": QColor("#3d1e1e"),
    "UND": QColor("#3d3a1e"),
}

LEG_TEXT_COLORS = {
    "WIN": QColor("#2ecc71"),
    "LOS": QColor("#e74c3c"),
    "UND": QColor("#f1c40f"),
}


class TicketWorker(QThread):
    finished = Signal(dict, str)

    def __init__(self, ticket_id):
        super().__init__()
        self.ticket_id = ticket_id

    def run(self):
        try:
            response = requests.post(
                API_URL, headers=HEADERS,
                data=f"TicketNumber={self.ticket_id}", timeout=15
            )
            response.raise_for_status()
            self.finished.emit(response.json(), "")
        except Exception as e:
            self.finished.emit({}, str(e))


def clean_competition_name(raw_name):
    parts = [p.strip() for p in raw_name.split(" - ") if p.strip()]
    return " / ".join(parts)


class TicketChecker(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Totelepep.mu Ticket Tracker v{APP_VERSION} — YashvirGaming")
        self.resize(980, 680)
        self.worker = None
        self.all_bets = []
        self.current_filter = "ALL"
        self.previous_outcomes = {}
        self.countdown_sec = 0
        self.refresh_interval = 120  # 2 minutes

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._on_timer_tick)

        self._build_ui()
        self._apply_theme()
        self._load_saved_tickets()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # Header Row
        header_row = QHBoxLayout()
        title = QLabel("Totelepep Ticket Tracker")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        header_row.addWidget(title)
        header_row.addStretch()

        self.live_btn = QPushButton("Watch Live / Highlights")
        self.live_btn.setObjectName("liveBtn")
        self.live_btn.clicked.connect(lambda: webbrowser.open(LIVE_URL))
        header_row.addWidget(self.live_btn)
        main_layout.addLayout(header_row)

        # Tabs
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        self.tracker_tab = QWidget()
        self.about_tab = QWidget()
        self.tabs.addTab(self.tracker_tab, "Ticket Tracker")
        self.tabs.addTab(self.about_tab, "About / Credits")

        self._build_tracker_tab()
        self._build_about_tab()

    def _build_tracker_tab(self):
        layout = QVBoxLayout(self.tracker_tab)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Input + History Row
        input_row = QHBoxLayout()
        self.ticket_input = QLineEdit()
        self.ticket_input.setPlaceholderText("Paste ticket number e.g. AFF-8720304")
        self.ticket_input.returnPressed.connect(self.search_ticket)

        self.history_combo = QComboBox()
        self.history_combo.setMinimumWidth(140)
        self.history_combo.setToolTip("Recent tickets from Tickets.txt")
        self.history_combo.currentTextChanged.connect(self._on_history_selected)

        self.search_btn = QPushButton("Submit")
        self.search_btn.clicked.connect(self.search_ticket)

        self.copy_btn = QPushButton("Copy Summary")
        self.copy_btn.setObjectName("secondaryBtn")
        self.copy_btn.clicked.connect(self.copy_summary)

        input_row.addWidget(self.ticket_input, 3)
        input_row.addWidget(self.history_combo, 1)
        input_row.addWidget(self.search_btn)
        input_row.addWidget(self.copy_btn)
        layout.addLayout(input_row)

        # Auto-refresh + Sound Alert Row
        controls_row = QHBoxLayout()
        self.auto_refresh_cb = QCheckBox("Auto-refresh every 2 min (while UNDECIDED)")
        self.auto_refresh_cb.toggled.connect(self._toggle_auto_refresh)

        self.sound_cb = QCheckBox("Sound alert on leg update")
        self.sound_cb.setChecked(True)

        self.countdown_label = QLabel("")
        self.countdown_label.setStyleSheet("color: #9b9bb5; font-size: 11px;")

        controls_row.addWidget(self.auto_refresh_cb)
        controls_row.addWidget(self.sound_cb)
        controls_row.addStretch()
        controls_row.addWidget(self.countdown_label)
        layout.addLayout(controls_row)

        # Status & Meta Summary
        status_row = QHBoxLayout()
        self.status_label = QLabel("")
        self.status_label.setFont(QFont("Segoe UI", 14, QFont.Bold))

        self.counts_label = QLabel("")
        self.counts_label.setFont(QFont("Segoe UI", 11, QFont.Bold))

        self.odds_label = QLabel("")
        self.odds_label.setFont(QFont("Segoe UI", 10))
        self.odds_label.setStyleSheet("color: #b8b8d0;")

        status_row.addWidget(self.status_label)
        status_row.addSpacing(16)
        status_row.addWidget(self.counts_label)
        status_row.addStretch()
        status_row.addWidget(self.odds_label)
        layout.addLayout(status_row)

        self.meta_label = QLabel("")
        self.meta_label.setFont(QFont("Segoe UI", 10))
        layout.addWidget(self.meta_label)

        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        layout.addWidget(divider)

        # Filter Buttons
        filter_row = QHBoxLayout()
        filter_row.addWidget(QLabel("Filter:"))
        self.filter_buttons = {}
        for key, label in [("ALL", "All"), ("UND", "Pending (UND)"), ("WIN", "Won (WIN)"), ("LOS", "Lost (LOS)")]:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setObjectName("filterBtn")
            btn.clicked.connect(lambda checked, k=key: self.set_filter(k))
            self.filter_buttons[key] = btn
            filter_row.addWidget(btn)
        self.filter_buttons["ALL"].setChecked(True)
        filter_row.addStretch()
        layout.addLayout(filter_row)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Time", "Match", "Market", "Pick", "Odds", "Result"]
        )
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        for col in (0, 2, 3, 4, 5):
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.setAlternatingRowColors(False)
        layout.addWidget(self.table)

    def _build_about_tab(self):
        layout = QVBoxLayout(self.about_tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        info_box = QTextBrowser()
        info_box.setOpenExternalLinks(True)
        info_box.setHtml(f"""
            <h2 style="color: #7c5cff; margin-bottom: 6px;">Totelepep Ticket Tracker v{APP_VERSION}</h2>
            <p>A lightweight desktop utility built with <b>Python &amp; PySide6</b> to check and track
            ticket statuses in real time with live auto-refresh, filtering, remaining-odds calculation,
            and sound alerts.</p>

            <h3 style="color: #f1c40f; margin-top: 16px;">Disclaimer</h3>
            <p>This tool is an independent personal project and is <b>NOT affiliated with, endorsed by,
            sponsored by, or officially connected to totelepep.mu</b> in any way. All match data and ticket
            statuses belong to their respective owners. Use responsibly.</p>

            <h3 style="color: #2ecc71; margin-top: 16px;">Developer Credits</h3>
            <p>Created by <b>Yashvir Gaming</b><br/>
            GitHub: <a href="{GITHUB_URL}" style="color: #7c5cff;">{GITHUB_URL}</a><br/>
            YouTube: <a href="{YOUTUBE_URL}" style="color: #7c5cff;">{YOUTUBE_URL}</a></p>

            <h3 style="color: #b8b8d0; margin-top: 16px;">Features</h3>
            <ul>
              <li>Live auto-refresh with countdown timer (stops automatically once settled)</li>
              <li>Remaining odds multiplier for pending (UND) legs</li>
              <li>Smart table filtering (All / UND / WIN / LOS)</li>
              <li>Automatic ticket history saved in <code>Tickets.txt</code></li>
              <li>One-click Watch Live / Highlights link (opens in your default browser)</li>
              <li>Copy clean ticket summary to clipboard</li>
            </ul>
        """)
        layout.addWidget(info_box)

        btn_row = QHBoxLayout()
        gh_btn = QPushButton("Open GitHub (YashvirGaming)")
        gh_btn.clicked.connect(lambda: webbrowser.open(GITHUB_URL))
        yt_btn = QPushButton("Open YouTube Channel")
        yt_btn.setObjectName("secondaryBtn")
        yt_btn.clicked.connect(lambda: webbrowser.open(YOUTUBE_URL))
        btn_row.addWidget(gh_btn)
        btn_row.addWidget(yt_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

    def _apply_theme(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e2e;
                color: #e0e0e0;
                font-family: 'Segoe UI';
            }
            QTabWidget::pane {
                border: 1px solid #3d3d55;
                border-radius: 6px;
                background-color: #1e1e2e;
            }
            QTabBar::tab {
                background-color: #2a2a3d;
                color: #b8b8d0;
                padding: 8px 18px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 4px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #7c5cff;
                color: white;
            }
            QLineEdit, QComboBox {
                background-color: #2a2a3d;
                border: 1px solid #3d3d55;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #7c5cff;
            }
            QPushButton {
                background-color: #7c5cff;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #6a4de8;
            }
            QPushButton:disabled {
                background-color: #4a4a5e;
            }
            QPushButton#liveBtn {
                background-color: #e74c3c;
            }
            QPushButton#liveBtn:hover {
                background-color: #c0392b;
            }
            QPushButton#secondaryBtn {
                background-color: #2a2a3d;
                border: 1px solid #3d3d55;
            }
            QPushButton#secondaryBtn:hover {
                background-color: #3d3d55;
            }
            QPushButton#filterBtn {
                background-color: #2a2a3d;
                padding: 5px 12px;
                font-size: 11px;
            }
            QPushButton#filterBtn:checked {
                background-color: #7c5cff;
                color: white;
            }
            QProgressBar {
                background-color: #2a2a3d;
                border-radius: 4px;
            }
            QProgressBar::chunk {
                background-color: #2ecc71;
                border-radius: 4px;
            }
            QTableWidget {
                background-color: #16161f;
                border: 1px solid #3d3d55;
                border-radius: 6px;
                gridline-color: #2a2a3d;
                font-size: 11px;
            }
            QHeaderView::section {
                background-color: #2a2a3d;
                color: #e0e0e0;
                padding: 6px;
                border: none;
                font-weight: bold;
            }
            QTextBrowser {
                background-color: #16161f;
                border: 1px solid #3d3d55;
                border-radius: 6px;
                padding: 12px;
                font-size: 12px;
            }
        """)

    def _load_saved_tickets(self):
        if not os.path.exists(TICKETS_FILE):
            return
        try:
            with open(TICKETS_FILE, "r", encoding="utf-8") as f:
                tickets = [line.strip() for line in f if line.strip()]
            if tickets:
                self.history_combo.blockSignals(True)
                self.history_combo.addItems(tickets)
                self.history_combo.blockSignals(False)
                self.ticket_input.setText(tickets[0])
        except Exception:
            pass

    def _save_ticket_to_history(self, ticket_id):
        tickets = []
        if os.path.exists(TICKETS_FILE):
            try:
                with open(TICKETS_FILE, "r", encoding="utf-8") as f:
                    tickets = [line.strip() for line in f if line.strip()]
            except Exception:
                pass
        if ticket_id in tickets:
            tickets.remove(ticket_id)
        tickets.insert(0, ticket_id)
        tickets = tickets[:20]  # keep last 20

        try:
            with open(TICKETS_FILE, "w", encoding="utf-8") as f:
                f.write("\n".join(tickets) + "\n")
        except Exception:
            pass

        self.history_combo.blockSignals(True)
        self.history_combo.clear()
        self.history_combo.addItems(tickets)
        self.history_combo.blockSignals(False)

    def _on_history_selected(self, text):
        if text:
            self.ticket_input.setText(text)

    def _toggle_auto_refresh(self, enabled):
        if enabled:
            self.countdown_sec = self.refresh_interval
            self.refresh_timer.start(1000)
            self._update_countdown_label()
        else:
            self.refresh_timer.stop()
            self.countdown_label.setText("")

    def _on_timer_tick(self):
        self.countdown_sec -= 1
        if self.countdown_sec <= 0:
            self.countdown_sec = self.refresh_interval
            if self.ticket_input.text().strip():
                self.search_ticket(silent=True)
        self._update_countdown_label()

    def _update_countdown_label(self):
        mins, secs = divmod(max(0, self.countdown_sec), 60)
        self.countdown_label.setText(f"Next refresh in {mins:02d}:{secs:02d}")

    def search_ticket(self, silent=False):
        ticket_id = self.ticket_input.text().strip()
        if not ticket_id:
            return
        self._save_ticket_to_history(ticket_id)
        self.search_btn.setEnabled(False)
        self.search_btn.setText("Searching...")
        if not silent:
            self.status_label.setText("")
            self.counts_label.setText("")
            self.odds_label.setText("")
            self.meta_label.setText("")
            self.table.setRowCount(0)

        self.worker = TicketWorker(ticket_id)
        self.worker.finished.connect(self.on_result)
        self.worker.start()

    def on_result(self, data, error):
        self.search_btn.setEnabled(True)
        self.search_btn.setText("Submit")

        if error or not data.get("isSuccess"):
            self.status_label.setText("ERROR")
            self.status_label.setStyleSheet("color: #e74c3c;")
            self.meta_label.setText(error or data.get("errorMessage", "Unknown error"))
            return

        transaction = data.get("transaction", {})
        status = transaction.get("status", "UNKNOWN")
        color = STATUS_COLORS.get(status, "#e0e0e0")
        self.status_label.setText(status)
        self.status_label.setStyleSheet(f"color: {color};")

        booking_ref = transaction.get("bookingRef", "N/A")
        booking_date = transaction.get("bookingDate", "N/A")
        self.meta_label.setText(f"Ref: {booking_ref}    |    Booked: {booking_date}")

        if status in ("WINNER", "LOSER") and self.auto_refresh_cb.isChecked():
            self.auto_refresh_cb.setChecked(False)

        raw_bets = transaction.get("bets", [])
        parsed = []
        win_count = los_count = und_count = 0
        rem_odds = 1.0
        leg_changed = False

        for bet in raw_bets:
            raw_name = bet.get("competitionName", "")
            outcome = "UND"
            for tag in ("WIN", "LOS", "UND"):
                if raw_name.strip().endswith(tag):
                    outcome = tag
                    raw_name = raw_name.rsplit("-", 1)[0].strip()
                    break

            match_name = clean_competition_name(raw_name)
            prev = self.previous_outcomes.get(match_name)
            if prev is not None and prev != outcome:
                leg_changed = True
            self.previous_outcomes[match_name] = outcome

            odd_val = bet.get("optionOdd", "N/A")
            if outcome == "WIN":
                win_count += 1
            elif outcome == "LOS":
                los_count += 1
            else:
                und_count += 1
                try:
                    rem_odds *= float(odd_val)
                except (ValueError, TypeError):
                    pass

            parsed.append({
                "time": bet.get("betTime", "N/A"),
                "match": match_name,
                "market": (bet.get("marketCode") or "").strip(),
                "pick": bet.get("optionName", "N/A"),
                "odd": str(odd_val),
                "outcome": outcome,
            })

        if leg_changed and self.sound_cb.isChecked():
            QApplication.beep()

        self.all_bets = parsed
        total = len(parsed)
        settled = win_count + los_count
        self.counts_label.setText(
            f"<span style='color:#2ecc71'>{win_count} WIN</span>  |  "
            f"<span style='color:#e74c3c'>{los_count} LOS</span>  |  "
            f"<span style='color:#f1c40f'>{und_count} UND</span>"
        )
        if und_count > 0:
            self.odds_label.setText(f"Remaining Odds (UND): {rem_odds:.2f}x")
        else:
            self.odds_label.setText("All legs settled")

        self.progress_bar.setMaximum(max(1, total))
        self.progress_bar.setValue(settled)

        self._render_table()

    def set_filter(self, key):
        self.current_filter = key
        for k, btn in self.filter_buttons.items():
            btn.setChecked(k == key)
        self._render_table()

    def _render_table(self):
        filtered = (
            self.all_bets if self.current_filter == "ALL"
            else [b for b in self.all_bets if b["outcome"] == self.current_filter]
        )
        self.table.setRowCount(len(filtered))

        for row, bet in enumerate(filtered):
            outcome = bet["outcome"]
            values = [bet["time"], bet["match"], bet["market"], bet["pick"], bet["odd"], outcome]
            bg = LEG_COLORS.get(outcome, QColor("#16161f"))
            fg = LEG_TEXT_COLORS.get(outcome, QColor("#e0e0e0"))

            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setBackground(bg)
                if col == 5:
                    item.setForeground(fg)
                    item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                self.table.setItem(row, col, item)

        self.table.resizeRowsToContents()

    def copy_summary(self):
        if not self.all_bets:
            return
        lines = [
            f"Ticket: {self.ticket_input.text().strip()} | Status: {self.status_label.text()}",
            f"{self.meta_label.text()}",
            "-" * 45,
        ]
        for b in self.all_bets:
            lines.append(f"[{b['outcome']}] {b['match']} | {b['pick']} @ {b['odd']}")
        QApplication.clipboard().setText("\n".join(lines))
        self.copy_btn.setText("Copied!")
        QTimer.singleShot(1500, lambda: self.copy_btn.setText("Copy Summary"))


def main():
    app = QApplication(sys.argv)
    window = TicketChecker()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()