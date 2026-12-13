# DeepSeekちゃん 3D モーション・プレイグラウンド

[English](README.md) | [한국어](README.ko.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

**ライブデモ:** https://banipest.github.io/deepseek-chan-3d/  
**制作記:** [ブログ（日本語）](https://banipest.com/posts/deepseek-chan-3d/ja/) · [MAKING_OF.md (EN)](MAKING_OF.md)

<p align="center">
  <a href="https://banipest.github.io/deepseek-chan-3d/">
    <img src="assets/hero.webp" alt="DeepSeekちゃん 3D モーションデモ" width="520" />
  </a>
</p>

新しくリリースされた **GPT-6.3 Astra の 3D モデリング性能テスト**として、Blender Python（`bpy`）と Three.js のみで **100% コード生成した 3D アニメちびキャラ（DeepSeekちゃん）** と、その場移動インタラクティブ・プロトタイプです。

## 主な特徴

- **100% プロシージャル 3D モデリング（`bpy`）**: 三面図をもとに反復比較・微調整を重ねて構築しました。2段階トゥーンシェーディング、濃紺インバーテッドハル 2D アウトライン、多層ウェーブヘア、フリル付きメイドカチューシャ、クジラ耳・尻尾、クールなジト目とちびキャラ横顔ラインを再現しています。
- **シームレスなその場モーション（`Idle` / `Walk` / `Run`）**: 16 ボーンリグにより呼吸・まばたき・歩行・走行を位相同期ブレンドし、髪・スカート・尻尾の揺れも表現しています。
- **ミニマル・ワイヤーフレーム・ビューアー（Three.js）**:
  - キャラクターは中央に固定されたまま、中心→ポインターのベクトル方向へ滑らかに旋回します。
  - 中心からの距離に応じて **Idle → Walk → Run** と再生速度が連続的に変化します。
  - **自動視線追従**: 待機中は頭部ボーンと瞳（シェーダー UV シフト）がポインターを追い、移動中は進行方向を自然に先読みします。
  - **3D カメラ回転・ズーム**: ワールド空間スクロール・ワイヤーフレームグリッド、同心円レティクル、リアルタイム 3D ベクトル矢印とともに自由に視点を動かせます。
- **軽量・完全自己完結**: Draco 圧縮 GLB とローカル同梱の Three.js・Draco WASM デコーダーにより外部 CDN 不要で高速に動作します。

## 操作方法

| 環境 | アクション | 操作 |
|---|---|---|
| **PC** | 歩行・走行＆視線 | マウスカーソル移動（中心から遠いほど高速） |
| **PC** | カメラ回転 | マウスドラッグ（左右どちらでも可） |
| **PC** | ズーム | マウスホイール |
| **PC** | 視点リセット | ダブルクリック |
| **モバイル** | 歩行・走行＆視線 | 1本指フローティング仮想ジョイスティック（任意の位置でタッチ＆スライド） |
| **モバイル** | ズーム＆回転 | 2本指ピンチ＆ドラッグ |
| **モバイル** | 視点リセット | ダブルタップ |

## ローカル実行

```bash
python3 -m http.server 8000 --directory docs
```

ブラウザで `http://127.0.0.1:8000/` を開いてください。

## ディレクトリ構成

```text
├── docs/                        # GitHub Pages 向け静的 Web アプリ
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   ├── deepseek-locomotion.glb  # Draco 圧縮 3D モデル + Idle/Walk/Run
│   └── vendor/                  # 同梱 Three.js + GLTFLoader + DRACOLoader
├── scripts/                     # Blender Python (bpy) モデリング・リギングスクリプト
└── LICENSE
```

## ライセンス

本リポジトリのコードおよび生成 3D アセットは [MIT License](LICENSE) で公開しています。`docs/vendor/` 内のサードパーティ製ライブラリ（Three.js MIT、Draco Apache-2.0）は各元のライセンスに従います。
