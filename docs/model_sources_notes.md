# 模型来源调研记录

本项目目标是制作一个可在电脑本地离线部署的人物抠图与背景替换程序。已确认以下模型来源：

1. **MODNet ONNX**：Hugging Face 仓库 `onnx-community/modnet-webnn` 提供 ONNX 权重，页面标注许可为 **Apache-2.0**，用途为 `background-removal`、`portrait-matting`，可用于无 trimap 的人物/肖像抠图。页面示例说明其输出为 alpha matte/mask。
2. **U²-Net 官方仓库**：GitHub `xuebinqin/U-2-Net` 为 U²-Net 官方代码库，页面说明 U²-Net 发表在 Pattern Recognition 2020，可用于显著目标检测、背景移除，也提供 `u2net_human_seg`、`u2net_portrait` 等相关预训练模型下载说明。仓库页面标注 Apache-2.0 license。

开发策略：优先使用 ONNX Runtime 进行本地推理，保证离线部署时不依赖云端服务。U²-Net 可使用 ONNX 权重；MODNet 可使用 ONNX 权重。程序界面提供红、蓝、白背景、用户自定义颜色，以及上传背景图片。输出图像可保存为 PNG/JPG。所有模型文件放入本地 `models/` 目录。
