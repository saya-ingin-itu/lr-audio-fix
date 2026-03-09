"""
LR Audio Fix - イヤホン左右チェック＆修正アプリ
左右のチャンネルが正しいか確認し、逆の場合はEqualizer APOで
システム全体の音声を入れ替えます。
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import sounddevice as sd
import threading
import os
import sys
import ctypes


def is_admin():
    """管理者権限で実行されているか確認"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def run_as_admin():
    """管理者権限で自分自身を再起動"""
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, " ".join(sys.argv), None, 1
    )

SAMPLE_RATE = 44100
DURATION = 1.0  # seconds
FREQ = 440  # Hz (A4)

# Equalizer APO の設定ファイルパス
EAPO_CONFIG_PATH = r"C:\Program Files\EqualizerAPO\config\config.txt"
EAPO_SWAP_LINE = "Copy: L=R R=L"
EAPO_NORMAL_LINE = "# LR Audio Fix: normal mode (no swap)"


def generate_tone(freq, duration, sr):
    """サイン波のテストトーンを生成"""
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    fade_len = int(sr * 0.02)
    tone = np.sin(2 * np.pi * freq * t).astype(np.float32)
    tone[:fade_len] *= np.linspace(0, 1, fade_len)
    tone[-fade_len:] *= np.linspace(1, 0, fade_len)
    return tone


def is_eapo_installed():
    """Equalizer APO がインストールされているか確認"""
    return os.path.exists(os.path.dirname(EAPO_CONFIG_PATH))


def read_eapo_swap_state():
    """現在の Equalizer APO の設定からスワップ状態を読み取る"""
    if not os.path.exists(EAPO_CONFIG_PATH):
        return False
    try:
        with open(EAPO_CONFIG_PATH, "r", encoding="utf-8") as f:
            content = f.read()
        return EAPO_SWAP_LINE in content
    except Exception:
        return False


def write_eapo_config(swapped):
    """Equalizer APO の設定ファイルを書き換える"""
    if swapped:
        content = f"# LR Audio Fix - チャンネルスワップ有効\n{EAPO_SWAP_LINE}\n"
    else:
        content = f"{EAPO_NORMAL_LINE}\n"
    with open(EAPO_CONFIG_PATH, "w", encoding="utf-8") as f:
        f.write(content)


class LRAudioFixApp:
    def __init__(self, root):
        self.root = root
        self.root.title("LR Audio Fix")
        self.root.geometry("420x560")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.playing = False
        self.tone = generate_tone(FREQ, DURATION, SAMPLE_RATE)

        # Equalizer APO の状態を確認
        self.eapo_available = is_eapo_installed()
        self.swapped = read_eapo_swap_state() if self.eapo_available else False

        self._build_ui()

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#1e1e2e")
        style.configure("Title.TLabel", background="#1e1e2e", foreground="#cdd6f4",
                         font=("Segoe UI", 18, "bold"))
        style.configure("Sub.TLabel", background="#1e1e2e", foreground="#a6adc8",
                         font=("Segoe UI", 10))
        style.configure("Status.TLabel", background="#1e1e2e", foreground="#a6e3a1",
                         font=("Segoe UI", 12, "bold"))
        style.configure("StatusBad.TLabel", background="#1e1e2e", foreground="#f38ba8",
                         font=("Segoe UI", 12, "bold"))
        style.configure("Warn.TLabel", background="#1e1e2e", foreground="#f9e2af",
                         font=("Segoe UI", 10))

        main = ttk.Frame(self.root)
        main.pack(fill="both", expand=True, padx=24, pady=20)

        # タイトル
        ttk.Label(main, text="LR Audio Fix", style="Title.TLabel").pack(pady=(0, 4))
        ttk.Label(main, text="イヤホンの左右が正しいかテストし、修正します",
                  style="Sub.TLabel").pack(pady=(0, 20))

        # テストボタンエリア
        test_frame = ttk.Frame(main)
        test_frame.pack(fill="x", pady=(0, 16))

        btn_cfg = dict(font=("Segoe UI", 13, "bold"), width=14, height=2,
                       relief="flat", cursor="hand2", bd=0)

        self.btn_left = tk.Button(test_frame, text="◀ 左テスト",
                                  bg="#89b4fa", fg="#1e1e2e",
                                  activebackground="#74c7ec",
                                  command=lambda: self._play("left"), **btn_cfg)
        self.btn_left.pack(side="left", expand=True, padx=(0, 6))

        self.btn_right = tk.Button(test_frame, text="右テスト ▶",
                                   bg="#f9e2af", fg="#1e1e2e",
                                   activebackground="#f5c2e7",
                                   command=lambda: self._play("right"), **btn_cfg)
        self.btn_right.pack(side="right", expand=True, padx=(6, 0))

        # 両方テスト
        self.btn_both = tk.Button(main, text="🎧 左右交互テスト",
                                  bg="#cba6f7", fg="#1e1e2e",
                                  activebackground="#b4befe",
                                  font=("Segoe UI", 13, "bold"),
                                  width=30, height=2, relief="flat",
                                  cursor="hand2", bd=0,
                                  command=lambda: self._play("both"))
        self.btn_both.pack(pady=(0, 24))

        # 区切り線
        tk.Frame(main, height=1, bg="#45475a").pack(fill="x", pady=(0, 20))

        # Equalizer APO ステータス
        if self.eapo_available:
            eapo_text = "✓ Equalizer APO 検出済み — システム全体に適用可能"
            eapo_style = "Status.TLabel"
        else:
            eapo_text = "⚠ Equalizer APO 未検出 — テスト音のみに適用"
            eapo_style = "Warn.TLabel"
        ttk.Label(main, text=eapo_text, style=eapo_style).pack(pady=(0, 12))

        # スワップステータス
        self.status_var = tk.StringVar()
        self.status_label = ttk.Label(main, textvariable=self.status_var,
                                       style="Status.TLabel")
        self.status_label.pack(pady=(0, 16))

        # スワップボタン
        self.btn_swap = tk.Button(main, text="",
                                  bg="#a6e3a1", fg="#1e1e2e",
                                  activebackground="#94e2d5",
                                  font=("Segoe UI", 14, "bold"),
                                  width=28, height=2, relief="flat",
                                  cursor="hand2", bd=0,
                                  command=self._toggle_swap)
        self.btn_swap.pack(pady=(0, 16))

        # 初期状態を反映
        self._update_swap_ui()

        # 説明テキスト
        ttk.Label(main, text="使い方: テストボタンで左右を確認 →\n"
                             "逆に聞こえたら「左右を入れ替える」を押す →\n"
                             "もう一度テストして正しいか確認",
                  style="Sub.TLabel", justify="center").pack(pady=(8, 0))

        if self.eapo_available:
            ttk.Label(main, text="※ Equalizer APO経由でシステム全体の\n"
                                 "    音声チャンネルを入れ替えます（即時反映）",
                      style="Sub.TLabel", justify="center").pack(pady=(12, 0))
        else:
            ttk.Label(main, text="※ Equalizer APOをインストールすると\n"
                                 "    システム全体の音声を入れ替えられます\n"
                                 "    https://sourceforge.net/projects/equalizerapo/",
                      style="Sub.TLabel", justify="center").pack(pady=(12, 0))

    def _update_swap_ui(self):
        """スワップ状態に応じてUIを更新"""
        if self.swapped:
            self.status_var.set("⇄ スワップモード（左右入れ替え中）")
            self.status_label.configure(style="StatusBad.TLabel")
            self.btn_swap.configure(text="🔄 元に戻す", bg="#f38ba8")
        else:
            self.status_var.set("✓ 通常モード（左右そのまま）")
            self.status_label.configure(style="Status.TLabel")
            self.btn_swap.configure(text="🔄 左右を入れ替える", bg="#a6e3a1")

    def _get_stereo(self, channel):
        """指定チャンネルのステレオ信号を作成"""
        # テスト音はスワップせず常にそのまま再生
        # （Equalizer APOがシステム側でスワップするため）
        stereo = np.zeros((len(self.tone), 2), dtype=np.float32)
        if channel == "left":
            stereo[:, 0] = self.tone
        elif channel == "right":
            stereo[:, 1] = self.tone
        return stereo

    def _play(self, channel):
        """テストトーンを再生"""
        if self.playing:
            return
        self.playing = True
        self._set_buttons_state("disabled")

        def _do_play():
            try:
                if channel == "both":
                    sd.play(self._get_stereo("left"), SAMPLE_RATE)
                    sd.wait()
                    sd.play(self._get_stereo("right"), SAMPLE_RATE)
                    sd.wait()
                else:
                    sd.play(self._get_stereo(channel), SAMPLE_RATE)
                    sd.wait()
            except Exception as e:
                print(f"再生エラー: {e}")
            finally:
                self.playing = False
                self.root.after(0, lambda: self._set_buttons_state("normal"))

        threading.Thread(target=_do_play, daemon=True).start()

    def _set_buttons_state(self, state):
        self.btn_left.configure(state=state)
        self.btn_right.configure(state=state)
        self.btn_both.configure(state=state)
        self.btn_swap.configure(state=state)

    def _toggle_swap(self):
        new_state = not self.swapped

        if self.eapo_available:
            try:
                write_eapo_config(new_state)
                self.swapped = new_state
            except PermissionError:
                messagebox.showerror(
                    "権限エラー",
                    "Equalizer APOの設定ファイルに書き込めません。\n"
                    "アプリを管理者として実行してください。\n\n"
                    "右クリック → 「管理者として実行」")
                return
            except Exception as e:
                messagebox.showerror("エラー", f"設定の書き込みに失敗しました:\n{e}")
                return
        else:
            self.swapped = new_state

        self._update_swap_ui()

        if self.eapo_available:
            mode = "スワップ" if self.swapped else "通常"
            messagebox.showinfo("適用完了",
                                f"システム全体の音声を{mode}モードに変更しました。\n"
                                "すべてのアプリの音声に即時反映されます。")


def main():
    # 管理者権限チェック: Equalizer APOがある場合は管理者権限が必要
    if is_eapo_installed() and not is_admin():
        run_as_admin()
        sys.exit()

    root = tk.Tk()
    app = LRAudioFixApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
