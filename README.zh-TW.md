# DeepSeek醬 3D 動作互動展示

[English](README.md) | [한국어](README.ko.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

**線上體驗：** https://banipest.github.io/deepseek-chan-3d/  
**製作過程記錄：** [部落格（簡體中文）](https://banipest.com/posts/deepseek-chan-3d/zh/) · [MAKING_OF.md (EN)](MAKING_OF.md)

<p align="center">
  <a href="https://banipest.github.io/deepseek-chan-3d/">
    <img src="assets/hero.webp" alt="DeepSeek醬 3D 動作展示" width="520" />
  </a>
</p>

為了測試新推出的 **GPT-6.3 Astra 的 3D 建模能力**，完全透過 Blender Python（`bpy`）與 Three.js **純程式碼生成的 3D 日系 Q 版角色（DeepSeek醬）**，以及原地行走／奔跑互動原型。

## 核心特色

- **100% 程式碼程序化 3D 建模（`bpy`）**：依據三視圖反覆比對微調而成，具備二階賽璐璐卡通著色、深藍反向法線（Inverted Hull）2D 描邊、多層漸層長髮、荷葉邊女僕髮箍、鯨魚耳與尾，以及微垂眼瞼的冷酷半瞇眼（ジト目）與 Q 版側臉線條。
- **無縫原地動作混合（`Idle` / `Walk` / `Run`）**：16 根骨骼綁定，支援呼吸、眨眼、行走與奔跑的相位同步過渡，並帶有頭髮、裙襬與尾巴的慣性擺動。
- **極簡線框原型檢視器（Three.js）**：
  - 角色固定於畫面中央原地動作，隨著中心指向游標／觸控點的向量方向平滑轉身。
  - 依照距離中心的遠近，在 **Idle → Walk → Run** 之間連續切換並動態調整播放速度。
  - **自動視線追蹤**：待機時頭部骨骼與瞳孔（著色器 UV 位移）自然跟隨游標／觸控點，移動時則預先望向轉向方向。
  - **真實 3D 鏡頭旋轉與縮放**：搭配世界空間捲動線框地面網格、同心圓刻度、即時 3D 向量箭頭與平滑阻尼視角操作。
- **輕量且免外部相依**：採用 Draco 壓縮 GLB 與本地打包的 Three.js / Draco WASM 解碼器，不依賴外部 CDN。

## 操作方式

| 平台 | 功能 | 操作 |
|---|---|---|
| **電腦版** | 行走／奔跑與視線 | 移動滑鼠游標（離中心越遠越快） |
| **電腦版** | 旋轉鏡頭 | 滑鼠左鍵或右鍵拖曳 |
| **電腦版** | 縮放鏡頭 | 滑鼠滾輪 |
| **電腦版** | 重設鏡頭 | 雙擊畫面 |
| **手機版** | 行走／奔跑與視線 | 單指懸浮虛擬搖桿（任意位置按住滑動） |
| **手機版** | 縮放與旋轉鏡頭 | 雙指縮放與拖曳 |
| **手機版** | 重設鏡頭 | 雙擊螢幕 |

## 本機執行

```bash
python3 -m http.server 8000 --directory docs
```

於瀏覽器開啟 `http://127.0.0.1:8000/` 即可瀏覽。

## 授權條款

本儲存庫之程式碼與生成之 3D 資產以 [MIT License](LICENSE) 釋出。`docs/vendor/` 內之第三方函式庫（Three.js MIT、Draco Apache-2.0）維持其原始授權。
