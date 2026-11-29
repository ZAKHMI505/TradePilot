__version__ = "1.0.0"

import random
import sqlite3
from datetime import datetime
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window

BG = (0.035, 0.035, 0.045, 1)
PANEL = (0.075, 0.075, 0.09, 1)
RED = (0.85, 0.12, 0.19, 1)
GREEN = (0.12, 0.65, 0.38, 1)
MUTED = (0.67, 0.68, 0.72, 1)
WHITE = (0.95, 0.95, 0.97, 1)

class TradePilotApp(App):
    def build(self):
        self.title = "TradePilot"
        Window.clearcolor = BG
        self.price = 100.00
        self.balance = 10000.00
        self.start_balance = self.balance
        self.position = None
        self.auto_enabled = False
        self.paused = False
        self.last_signal = "WAIT"
        self.db = sqlite3.connect(str(Path(self.user_data_dir) / "trades.db"))
        self.db.execute("""CREATE TABLE IF NOT EXISTS trades
            (id INTEGER PRIMARY KEY, time TEXT, side TEXT, entry REAL,
             exit REAL, pnl REAL, status TEXT)""")
        self.db.commit()

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        header = BoxLayout(size_hint_y=None, height=dp(48))
        header.add_widget(self.label("TRADEPILOT", 20, WHITE, bold=True))
        header.add_widget(self.label("PAPER MODE  •  v1.0", 10, RED))
        root.add_widget(header)

        self.price_label = self.label("DEMO ASSET     $100.00", 19, WHITE, bold=True)
        root.add_widget(self.panel(self.price_label, 58))

        stats = GridLayout(cols=2, spacing=dp(8), size_hint_y=None, height=dp(86))
        self.balance_label = self.label("VIRTUAL BALANCE\n$10,000.00", 14, GREEN)
        self.pnl_label = self.label("SESSION P/L\n$0.00", 14, WHITE)
        stats.add_widget(self.panel(self.balance_label, 86))
        stats.add_widget(self.panel(self.pnl_label, 86))
        root.add_widget(stats)

        controls = GridLayout(cols=2, spacing=dp(8), size_hint_y=None, height=dp(100))
        controls.add_widget(self.action_button("BUY (PAPER)", GREEN, lambda *_: self.open_trade("BUY")))
        controls.add_widget(self.action_button("SELL (PAPER)", RED, lambda *_: self.open_trade("SELL")))
        controls.add_widget(self.action_button("CLOSE POSITION", (0.25,0.28,0.34,1), lambda *_: self.close_trade()))
        self.auto_btn = self.action_button("AUTO: OFF", (0.25,0.28,0.34,1), lambda *_: self.toggle_auto())
        controls.add_widget(self.auto_btn)
        root.add_widget(controls)

        settings = GridLayout(cols=2, spacing=dp(8), size_hint_y=None, height=dp(90))
        self.sl_input = TextInput(text="1.0", hint_text="Stop loss %", multiline=False,
                                  input_filter="float", size_hint_y=None, height=dp(42))
        self.tp_input = TextInput(text="2.0", hint_text="Take profit %", multiline=False,
                                  input_filter="float", size_hint_y=None, height=dp(42))
        settings.add_widget(self.field_box("STOP LOSS %", self.sl_input))
        settings.add_widget(self.field_box("TAKE PROFIT %", self.tp_input))
        root.add_widget(settings)

        self.status_label = self.label("STATUS: READY — simulated prices only", 11, MUTED)
        root.add_widget(self.panel(self.status_label, 42))

        root.add_widget(self.label("RECENT PAPER TRADES", 12, RED, bold=True))
        scroll = ScrollView()
        self.history = GridLayout(cols=1, spacing=dp(4), size_hint_y=None)
        self.history.bind(minimum_height=self.history.setter("height"))
        scroll.add_widget(self.history)
        root.add_widget(scroll)

        footer = self.label("Educational simulator • No broker connection • No real orders", 9, MUTED)
        root.add_widget(footer)
        Clock.schedule_interval(self.market_tick, 1.5)
        self.refresh_history()
        return root

    def label(self, text, size=14, color=WHITE, bold=False):
        return Label(text=text, font_size=dp(size), color=color, bold=bold,
                     halign="center", valign="middle")

    def panel(self, widget, height):
        box = BoxLayout(size_hint_y=None, height=dp(height), padding=dp(8))
        from kivy.graphics import Color, RoundedRectangle
        with box.canvas.before:
            Color(*PANEL)
            box.bg = RoundedRectangle(pos=box.pos, size=box.size, radius=[dp(10)])
        box.bind(pos=lambda inst, val: setattr(inst.bg, "pos", val),
                 size=lambda inst, val: setattr(inst.bg, "size", val))
        box.add_widget(widget)
        return box

    def action_button(self, text, color, callback):
        b = Button(text=text, background_normal="", background_color=color,
                   color=WHITE, font_size=dp(12), bold=True)
        b.bind(on_release=callback)
        return b

    def field_box(self, title, field):
        box = BoxLayout(orientation="vertical", spacing=dp(3))
        box.add_widget(self.label(title, 10, MUTED))
        box.add_widget(field)
        return box

    def market_tick(self, _dt):
        self.price = max(1, self.price + random.uniform(-0.65, 0.65))
        self.price_label.text = f"DEMO ASSET     ${self.price:,.2f}"
        if self.position:
            pnl = self.position["qty"] * (
                self.price - self.position["entry"]
                if self.position["side"] == "BUY"
                else self.position["entry"] - self.price
            )
            self.pnl_label.text = f"OPEN P/L\n${pnl:+,.2f}"
            change = ((self.price / self.position["entry"]) - 1) * 100
            if self.position["side"] == "SELL":
                change *= -1
            sl = self.read_percent(self.sl_input, 1.0)
            tp = self.read_percent(self.tp_input, 2.0)
            if change <= -sl:
                self.close_trade("STOP LOSS")
            elif change >= tp:
                self.close_trade("TAKE PROFIT")
        if self.auto_enabled and not self.position and not self.paused:
            # Demo-only signal: price movement is randomized, not a market prediction.
            signal = random.choice(["BUY", "SELL", "WAIT", "WAIT", "WAIT"])
            self.last_signal = signal
            if signal in ("BUY", "SELL"):
                self.open_trade(signal, automatic=True)
        self.update_stats()

    def read_percent(self, field, default):
        try:
            value = float(field.text)
            return max(0.1, min(value, 50.0))
        except (ValueError, TypeError):
            return default

    def open_trade(self, side, automatic=False):
        if self.position:
            self.status_label.text = "STATUS: Close the current position first."
            return
        qty = (self.balance * 0.01) / self.price
        self.position = {"side": side, "entry": self.price, "qty": qty,
                         "time": datetime.now().isoformat(timespec="seconds")}
        prefix = "AUTO PAPER" if automatic else "MANUAL PAPER"
        self.status_label.text = f"STATUS: {prefix} {side} opened at ${self.price:.2f}"
        self.refresh_history()

    def close_trade(self, reason="MANUAL CLOSE"):
        if not self.position:
            self.status_label.text = "STATUS: No open position."
            return
        p = self.position
        pnl = p["qty"] * (self.price - p["entry"] if p["side"] == "BUY"
                          else p["entry"] - self.price)
        self.balance += pnl
        self.db.execute("INSERT INTO trades(time,side,entry,exit,pnl,status) VALUES(?,?,?,?,?,?)",
                        (p["time"], p["side"], p["entry"], self.price, pnl, reason))
        self.db.commit()
        self.position = None
        self.status_label.text = f"STATUS: {reason} • P/L ${pnl:+.2f}"
        self.refresh_history()
        self.update_stats()

    def toggle_auto(self):
        self.auto_enabled = not self.auto_enabled
        self.auto_btn.text = "AUTO: ON" if self.auto_enabled else "AUTO: OFF"
        self.auto_btn.background_color = GREEN if self.auto_enabled else (0.25,0.28,0.34,1)
        self.status_label.text = "STATUS: Demo auto mode enabled" if self.auto_enabled else "STATUS: Auto mode disabled"

    def update_stats(self):
        total = self.balance - self.start_balance
        self.balance_label.text = f"VIRTUAL BALANCE\n${self.balance:,.2f}"
        if not self.position:
            self.pnl_label.text = f"SESSION P/L\n${total:+,.2f}"

    def refresh_history(self):
        self.history.clear_widgets()
        rows = self.db.execute("SELECT time,side,entry,exit,pnl,status FROM trades ORDER BY id DESC LIMIT 12").fetchall()
        if not rows:
            self.history.add_widget(self.label("No closed trades yet.", 11, MUTED))
        for time, side, entry, exit_price, pnl, status in rows:
            color = GREEN if pnl >= 0 else RED
            item = self.label(f"{side}  ${entry:.2f} → ${exit_price:.2f}   {pnl:+.2f}  ({status})",
                              10, color)
            self.history.add_widget(self.panel(item, 36))

    def on_stop(self):
        try:
            self.db.close()
        except Exception:
            pass

if __name__ == "__main__":
    TradePilotApp().run()
