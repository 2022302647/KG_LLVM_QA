# LLVM大模型调用程序

## 项目简介

本项目提供了一个灵活的LLVM大模型调用程序，支持手动选择不同的LLVM模型进行推理。该程序设计为模块化结构，便于扩展和维护。

## 功能特点

- **模型管理**：支持多种LLVM大模型，包括本地部署的模型和通过API调用的模型
- **手动选择**：用户可以通过命令行界面手动选择不同的LLVM模型
- **推理功能**：支持输入提示并生成响应
- **中文支持**：程序已经配置了UTF-8编码，支持中文输入和输出
- **模块化设计**：采用面向对象的设计，便于扩展和维护

## 安装说明

1. **克隆项目**：将项目文件复制到本地目录
2. **安装依赖**：本程序使用Python标准库，无需额外安装依赖
3. **配置API密钥**：
   - 打开`config.json`文件
   - 将相应模型的API密钥替换为实际的密钥
   - 对于本地模型，可根据需要修改模型路径
4. **准备模型**：
   - 对于本地模型：确保模型文件存在于`config.json`中指定的路径
   - 对于API模型：确保API密钥已正确配置在`config.json`中

## 使用方法

1. **运行程序**：在LLVM文件夹中执行
   ```bash
   python llvm_model_selector.py
   ```

2. **选择模型**：输入模型编号（1-7）选择要使用的模型

3. **输入提示**：输入要发送给模型的提示文本

4. **查看响应**：模型会生成并显示响应

5. **退出当前模型**：输入 'exit' 返回模型选择界面

6. **退出程序**：在模型选择界面输入 '0' 退出程序

## 可用模型

| 编号 | 模型名称 | 类型 | 描述 |
|------|---------|------|------|
| 1 | LLVM-7B | 本地 | 本地部署的LLVM 7B参数模型 |
| 2 | LLVM-13B | 本地 | 本地部署的LLVM 13B参数模型 |
| 3 | LLVM-API-7B | API | 通过API调用的LLVM 7B参数模型（示例模型，无实际API） |
| 4 | LLVM-API-13B | API | 通过API调用的LLVM 13B参数模型（示例模型，无实际API） |
| 5 | Doubao | API | 字节跳动豆包大模型 |
| 6 | DeepSeek | API | 深度求索DeepSeek大模型 |
| 7 | Wenxin | API | 百度文心一言大模型 |

## 扩展指南

### 添加新模型

要添加新的LLVM模型，需要在`LLVMModelManager.load_models()`方法中添加新的模型实例：

```python
# 添加本地模型
self.models.append(LLVMLocalModel(
    "模型名称",
    "模型描述",
    "模型路径"
))

# 或添加API模型
self.models.append(LLVMAPIModel(
    "模型名称",
    "模型描述",
    "API URL",
    "API密钥"
))
```

### 实现实际推理

当前的模型实现是占位符，实际使用时需要根据具体的模型库或API进行实现：

1. **本地模型**：在`LLVMLocalModel.generate()`方法中实现本地模型的推理逻辑
2. **API模型**：在`LLVMAPIModel.generate()`方法中实现API调用的推理逻辑

## 注意事项

1. **模型实现**：当前的模型实现是占位符，实际使用时需要根据具体的模型库或API进行实现
2. **API密钥**：使用API模型时需要在`config.json`文件中设置正确的API密钥
3. **模型路径**：本地模型需要确保模型路径正确配置在`config.json`文件中
4. **编码问题**：程序已经配置了UTF-8编码，确保终端也使用UTF-8编码以避免乱码
5. **配置文件安全**：`config.json`文件包含敏感信息，请不要将其提交到版本控制系统

## 配置文件说明

配置文件`config.json`用于存储API密钥和本地模型路径等敏感信息。以下是配置文件的格式：

```json
{
    "models": {
        "LLVM-API-7B": {
            "api_key": "your-api-key"
        },
        "LLVM-API-13B": {
            "api_key": "your-api-key"
        },
        "Doubao": {
            "api_key": "your-doubao-api-key"
        },
        "DeepSeek": {
            "api_key": "your-deepseek-api-key"
        },
        "Wenxin": {
            "api_key": "your-wenxin-api-key"
        }
    },
    "local_models": {
        "LLVM-7B": {
            "path": "./models/llvm-7b"
        },
        "LLVM-13B": {
            "path": "./models/llvm-13b"
        }
    }
}
```

**使用方法**：
1. 打开`config.json`文件
2. 将`your-api-key`等占位符替换为实际的API密钥
3. 根据需要修改本地模型的路径
4. 保存文件后重新运行程序

## API密钥获取指南

### 关于LLVM-API-7B和LLVM-API-13B

**注意**：LLVM-API-7B和LLVM-API-13B是示例模型，**不存在对应的真实API服务**。这是因为LLVM（Low Level Virtual Machine）本质上是一个编译器基础设施，并非大语言模型。我们在程序中使用这些名称是为了演示如何构建一个模型选择器框架。

### 获取真实API密钥

如果您希望使用真实的大语言模型API，可以从以下平台申请：

| 模型平台 | 申请途径 | 特点 |
|---------|---------|------|
| **豆包** | [字节跳动开放平台](https://open.bytedance.com/) | 多模态理解、对话能力强 |
| **DeepSeek** | [DeepSeek开放平台](https://platform.deepseek.com/) | 代码生成、数学推理能力突出 |
| **文心一言** | [百度智能云](https://cloud.baidu.com/) | 中文理解、行业知识整合 |
| **ChatGPT** | [OpenAI官网](https://platform.openai.com/) | 通用能力强、生态成熟 |

### 使用说明

1. **测试模拟响应**：直接运行程序，选择任何模型输入提示，即可看到模拟响应
2. **使用真实API**：
   - 从上述平台申请API密钥
   - 在`config.json`中替换对应模型的`api_key`字段
   - 重新运行程序，选择对应的模型进行交互

## 项目结构

```
KG_LLVM_QA/
├── utils.py                        # 项目共享工具（UTF-8编码设置）
└── LLVM/
    ├── llvm_model_selector.py      # 主程序文件
    ├── config.json                 # 配置文件（存储API密钥等敏感信息）
    └── README.md                   # 项目说明文档
```

## 代码说明

### 核心类

- **LLVMModel**：LLVM大模型基类，定义了模型的基本接口
- **LLVMLocalModel**：本地LLVM模型类，用于本地部署的模型
- **LLVMAPIModel**：API调用的LLVM模型类，用于通过API调用的模型
- **LLVMModelManager**：LLVM模型管理器，负责加载和管理可用的模型
- **LLVMModelCLI**：LLVM模型命令行界面，提供用户交互功能

### 主要方法

- **LLVMModel.generate()**：生成模型响应
- **LLVMAPIModel._build_request()**：根据模型名称构建对应的API请求
- **LLVMAPIModel._parse_response()**：根据模型名称解析对应的响应格式
- **LLVMAPIModel._mock_response()**：API调用失败时生成模拟响应
- **LLVMModelManager.load_models()**：加载可用的模型
- **LLVMModelManager.list_models()**：列出所有可用的模型
- **LLVMModelManager.get_model()**：根据ID获取模型
- **LLVMModelCLI.run()**：运行命令行界面

## 更新日志

### 2026-03-26
- 初始版本
- 实现了基本的模型选择和推理功能
- 支持本地模型和API模型
- 添加了中文支持
- 创建了项目README文档

### 2026-03-26 (更新)
- 添加了主流AI模型：豆包、DeepSeek、文心一言
- 实现了配置文件功能，支持从config.json读取API密钥
- 优化了API调用逻辑，适配不同模型的API格式
- 更新了README文档，添加了API密钥获取指南
- 改进了模拟响应，提供更个性化的体验

### 2026-05-17
- 重构LLVMAPIModel：将长方法拆分为`_build_request()`、`_parse_response()`、`_mock_response()`
- LLVMLocalModel与LLVMAPIModel统一共享`_MOCK_RESPONSES`字典
- 提取UTF-8编码设置到项目共享`utils.py`模块

## 联系方式

如果有任何问题或建议，请随时联系项目维护者。
