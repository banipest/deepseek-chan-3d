# DeepSeek娘 3D 动作交互演示

[English](README.md) | [한국어](README.ko.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

**在线体验：** https://banipest.github.io/deepseek-chan-3d/  
**制作过程记录：** [博客（简体中文）](https://banipest.com/posts/deepseek-chan-3d/zh/) · [MAKING_OF.md (EN)](MAKING_OF.md)

<p align="center">
  <a href="https://banipest.github.io/deepseek-chan-3d/">
    <img src="assets/hero.webp" alt="DeepSeek娘 3D 动作演示" width="520" />
  </a>
</p>

为了测试新发布的 **GPT-6.3 Astra 的 3D 建模能力**，完全通过 Blender Python（`bpy`）与 Three.js **纯代码生成的 3D 日系 Q 版角色（DeepSeek娘）**，以及原地行走/奔跑交互原型。

## 核心特性

- **100% 代码程序化 3D 建模（`bpy`）**：基于三视图反复比对微调而成，包含二阶赛璐璐卡通渲染、深蓝反向法线（Inverted Hull）2D 描边、多层渐变长发、荷叶边女仆发箍、鲸鱼耳与尾，以及微垂眼睑的半眯眼（ジト目）与 Q 版侧脸轮廓。
- **无缝原地动作混合（`Idle` / `Walk` / `Run`）**：16 根骨骼绑定，支持呼吸、眨眼、行走、奔跑的相位同步过渡，并带有头发、裙摆与尾巴的跟随摆动。
- **极简线框原型浏览器（Three.js）**：
  - 角色固定在画面中央原地动作，随中心指向光标/触点的向量方向平滑转身。
  - 根据距离中心的远近，在 **Idle → Walk → Run** 之间连续过渡并动态调节播放速度。
  - **自动视线追踪**：待机时头部骨骼与瞳孔（着色器 UV 偏移）自然跟随光标/触点，移动时预先看向转向方向。
  - **真实 3D 视角旋转与缩放**：包含世界空间滚动线框地面网格、同心圆刻度、实时 3D 向量箭头与阻尼镜头控制。
- **轻量且离线可用**：使用 Draco 压缩 GLB 与本地打包的 Three.js / Draco WASM 解码器，无需外部 CDN。

## 操作说明

| 平台 | 功能 | 操作方式 |
|---|---|---|
| **桌面端** | 行走 / 奔跑与视线 | 移动鼠标（离中心越远速度越快） |
| **桌面端** | 旋转镜头 | 鼠标左键或右键拖拽 |
| **桌面端** | 缩放镜头 | 鼠标滚轮 |
| **桌面端** | 重置镜头 | 双击画面 |
| **移动端** | 行走 / 奔跑与视线 | 单指悬浮虚拟摇杆（任意位置按住滑动） |
| **移动端** | 缩放与旋转镜头 | 双指捏合与拖拽 |
| **移动端** | 重置镜头 | 双击屏幕 |

## 本地运行

```bash
python3 -m http.server 8000 --directory docs
```

在浏览器中访问 `http://127.0.0.1:8000/` 即可体验。

## 许可证

本仓库代码及生成的 3D 资产采用 [MIT License](LICENSE) 开源。`docs/vendor/` 中的第三方库（Three.js MIT、Draco Apache-2.0）保留各自原始许可证。
