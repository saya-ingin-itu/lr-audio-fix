# LR Audio Fix

イヤホン・ヘッドホンの左右チャンネルが逆になっている問題を検出・修正するWindows用アプリです。

## 機能

- **左右テスト** — 左・右それぞれからテストトーンを再生して確認
- **左右交互テスト** — 左→右の順に自動再生
- **システム全体のチャンネルスワップ** — Equalizer APO連携で全アプリの音声を即時入れ替え

## スクリーンショット

ダークテーマのシンプルなGUIで、ボタンを押すだけで操作できます。

## インストール

### 方法1: exeファイル（推奨）
1. [Releases](../../releases) から `LR.Audio.Fix.exe` をダウンロード
2. ダブルクリックで起動

### 方法2: Pythonから実行
```bash
pip install sounddevice numpy
python lr_audio_fix.py
```

## システム全体の左右入れ替え

アプリ内のテスト音だけでなく、YouTube・ゲーム等すべての音声の左右を入れ替えるには:

1. [Equalizer APO](https://sourceforge.net/projects/equalizerapo/) をインストール
2. PCを再起動
3. LR Audio Fixを起動（自動で管理者権限を要求します）
4. 「左右を入れ替える」ボタンを押す

## 動作環境

- Windows 10 / 11
- Equalizer APO（システム全体のスワップに必要、テストのみなら不要）

## ライセンス

MIT
