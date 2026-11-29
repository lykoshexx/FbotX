"""fbotx -- the fbot7 chat bot as an Android app (Kivy).  Needs: kivy, numpy."""
import os
import sys
import threading
import traceback

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

HERE = os.path.dirname(os.path.abspath(__file__))
BOT_DIR = HERE
sys.path.insert(0, HERE)

BG = (0.07, 0.08, 0.10, 1)
BOT_BUBBLE = (0.16, 0.18, 0.22, 1)
USER_BUBBLE = (0.13, 0.42, 0.78, 1)
TEXT = (0.95, 0.96, 0.97, 1)
DIM = (0.65, 0.68, 0.72, 1)


class Bubble(Label):
    """A chat bubble that sizes itself to its text."""

    def __init__(self, text, colour, **kw):
        super().__init__(text=text, color=TEXT, font_size=sp(16), halign="left", valign="middle",
                         size_hint=(None, None), **kw)
        self.colour = colour
        self.pad = dp(12)
        self.max_w = Window.width * 0.78
        self.text_size = (self.max_w - 2 * self.pad, None)
        self.bind(texture_size=self._fit, pos=self._draw, size=self._draw)
        with self.canvas.before:
            self._c = Color(*colour)
            self._r = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(14)])

    def _fit(self, *_):
        w, h = self.texture_size
        self.size = (min(w, self.max_w - 2 * self.pad) + 2 * self.pad, h + 2 * self.pad)

    def _draw(self, *_):
        self._r.pos, self._r.size = self.pos, self.size


class Row(BoxLayout):
    def __init__(self, bubble, mine, **kw):
        super().__init__(orientation="horizontal", size_hint_y=None, padding=(dp(8), dp(4)), **kw)
        self.bubble = bubble
        if mine:
            self.add_widget(Widget())
        self.add_widget(bubble)
        if not mine:
            self.add_widget(Widget())
        bubble.bind(height=self._h)
        self._h()

    def _h(self, *_):
        self.height = self.bubble.height + dp(8)


class FbotxApp(App):
    title = "fbotx"

    def build(self):
        Window.clearcolor = BG
        Window.softinput_mode = "below_target"
        self.engine = None
        self.busy = True

        root = BoxLayout(orientation="vertical", padding=(0, dp(24), 0, 0))

        top = BoxLayout(size_hint_y=None, height=dp(48), padding=(dp(12), 0))
        top.add_widget(Label(text="fbotx", font_size=sp(20), bold=True, color=TEXT, halign="left",
                             size_hint_x=1, text_size=(Window.width * 0.6, None)))
        self.new_btn = Button(text="New chat", size_hint=(None, 1), width=dp(100),
                              background_normal="", background_color=BOT_BUBBLE, color=TEXT)
        self.new_btn.bind(on_release=self.new_chat)
        top.add_widget(self.new_btn)
        root.add_widget(top)

        self.scroll = ScrollView(do_scroll_x=False)
        self.log = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(2), padding=(0, dp(6)))
        self.log.bind(minimum_height=self.log.setter("height"))
        self.scroll.add_widget(self.log)
        root.add_widget(self.scroll)

        self.status = Label(text="Loading the bot...", size_hint_y=None, height=dp(24),
                            font_size=sp(13), color=DIM)
        root.add_widget(self.status)

        bar = BoxLayout(size_hint_y=None, height=dp(52), padding=dp(6), spacing=dp(6))
        self.box = TextInput(multiline=False, hint_text="Type a message", font_size=sp(16),
                             background_color=(0.16, 0.18, 0.22, 1), foreground_color=TEXT,
                             hint_text_color=DIM, cursor_color=TEXT, padding=(dp(12), dp(14)),
                             write_tab=False)
        self.box.bind(on_text_validate=self.send)
        self.send_btn = Button(text="Send", size_hint=(None, 1), width=dp(80), background_normal="",
                               background_color=USER_BUBBLE, color=TEXT)
        self.send_btn.bind(on_release=self.send)
        bar.add_widget(self.box)
        bar.add_widget(self.send_btn)
        root.add_widget(bar)
        return root

    def on_start(self):
        threading.Thread(target=self._load, daemon=True).start()

    # ---- background work -------------------------------------------------------------------------------------
    def _load(self):
        try:
            import engine
            eng = engine.Engine(BOT_DIR, notes_dir=self.user_data_dir)
            eng.load()
            self.engine = eng
            Clock.schedule_once(lambda dt: self._ready())
        except Exception:
            err = traceback.format_exc()
            Clock.schedule_once(lambda dt: self._fail(err))

    def _ready(self):
        self.busy = False
        self.status.text = ""
        self._add("Hi! I'm fbotx. Ask me something. Type :help to see the commands, for example :window 5 to change how much I remember.", mine=False)
        self.box.focus = True

    def _fail(self, err):
        self.status.text = "Could not load the bot"
        self._add(err[-900:], mine=False)

    def _reply(self, text):
        holder = {}
        try:
            def on_text(t):
                Clock.schedule_once(lambda dt, t=t: self._set(holder, t))
            Clock.schedule_once(lambda dt: self._start_bubble(holder))
            reply, _tool = self.engine.reply(text, on_text=on_text)
            Clock.schedule_once(lambda dt: self._set(holder, reply or "..."))
        except Exception:
            err = traceback.format_exc()
            Clock.schedule_once(lambda dt: self._set(holder, "Error:\n" + err[-600:]))
        Clock.schedule_once(lambda dt: self._done())

    # ---- UI helpers (main thread only) -----------------------------------------------------------------------
    def _add(self, text, mine):
        b = Bubble(text, USER_BUBBLE if mine else BOT_BUBBLE)
        self.log.add_widget(Row(b, mine))
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.05)
        return b

    def _start_bubble(self, holder):
        holder["b"] = self._add("...", mine=False)

    def _set(self, holder, text):
        b = holder.get("b")
        if b is not None:
            b.text = text
            Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.05)

    def _done(self):
        self.busy = False
        self.status.text = ""
        self.box.focus = True

    def send(self, *_):
        text = self.box.text.strip()
        if not text or self.busy or self.engine is None:
            self.box.focus = True
            return
        self.box.text = ""
        if text.startswith(":"):                      # chat commands: :window 5, :new, :history, :obs ..., :help
            self._add(text, mine=True)
            self._add(self.engine.command(text), mine=False)
            self.box.focus = True
            return
        self.busy = True
        self.status.text = "thinking..."
        self._add(text, mine=True)
        threading.Thread(target=self._reply, args=(text,), daemon=True).start()

    def new_chat(self, *_):
        if self.busy or self.engine is None:
            return
        self.engine.new_chat()
        self.log.clear_widgets()
        self._add("New chat. I forgot what we said.", mine=False)

    def on_pause(self):
        return True


if __name__ == "__main__":
    FbotxApp().run()
