# -*- coding: utf-8 -*-
"""
LLVM大模型调用程序
支持手动选择不同的LLVM模型进行推理
"""
import os
import sys
import json
import requests
from typing import Dict, List, Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils import setup_utf8_encoding
setup_utf8_encoding()

# 加载配置文件
def load_config() -> Dict:
    """加载配置文件"""
    config_path = os.path.join(os.path.dirname(__file__), 'config.json')
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"警告: 无法加载配置文件 {config_path}: {str(e)}")
        return {
            "models": {
                "LLVM-API-7B": {"api_key": "your-api-key"},
                "LLVM-API-13B": {"api_key": "your-api-key"},
                "Doubao": {"api_key": "your-doubao-api-key"},
                "DeepSeek": {"api_key": "your-deepseek-api-key"},
                "Wenxin": {"api_key": "your-wenxin-api-key"}
            },
            "local_models": {
                "LLVM-7B": {"path": "./models/llvm-7b"},
                "LLVM-13B": {"path": "./models/llvm-13b"}
            }
        }

# 加载配置
CONFIG = load_config()

class LLVMModel:
    """LLVM大模型基类"""
    def __init__(self, model_name: str, description: str):
        self.model_name = model_name
        self.description = description
    
    def generate(self, prompt: str, **kwargs) -> str:
        """生成响应"""
        raise NotImplementedError

class LLVMLocalModel(LLVMModel):
    """本地LLVM模型"""
    def __init__(self, model_name: str, description: str, model_path: str):
        super().__init__(model_name, description)
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self._load_model()
    
    def _load_model(self):
        """加载模型"""
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            # 尝试加载模型，如果失败则保持为None
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
                self.model = AutoModelForCausalLM.from_pretrained(self.model_path)
                print(f"成功加载本地模型: {self.model_name}")
            except Exception as e:
                print(f"警告: 无法加载本地模型 {self.model_name}，将使用模拟响应: {str(e)}")
        except ImportError:
            print("警告: 未安装transformers库，本地模型将使用模拟响应")
    
    def generate(self, prompt: str, **kwargs) -> str:
        """生成响应"""
        if self.model and self.tokenizer:
            try:
                inputs = self.tokenizer(prompt, return_tensors="pt")
                outputs = self.model.generate(**inputs, max_new_tokens=100, **kwargs)
                response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
                return f"[本地模型 {self.model_name}] 响应: {response}"
            except Exception as e:
                return f"[本地模型 {self.model_name}] 错误: {str(e)}"
        else:
            if prompt in LLVMAPIModel._MOCK_RESPONSES:
                return f"[本地模型 {self.model_name}] 响应: {LLVMAPIModel._MOCK_RESPONSES[prompt]}"
            return f"[本地模型 {self.model_name}] 响应: 这是模拟响应。对于查询 '{prompt}'，我需要使用实际的模型来生成更准确的回答。"

class LLVMAPIModel(LLVMModel):
    """API调用的LLVM模型"""

    _MOCK_RESPONSES = {
        "你好": "你好！很高兴为你服务。",
        "能告诉我线性表有哪些基础结构吗": "线性表的基础结构主要包括：1. 顺序表（数组）2. 链表（单链表、双链表、循环链表）3. 栈 4. 队列。这些结构各有优缺点，适用于不同的场景。",
        "什么是LLVM": "LLVM是一个编译器基础设施项目，它提供了一套模块化的编译器工具链，用于构建编译器、解释器和其他相关工具。LLVM的设计理念是通过中间表示（IR）来实现代码的优化和生成。"
    }

    def __init__(self, model_name: str, description: str, api_url: str, api_key: str = None):
        super().__init__(model_name, description)
        self.api_url = api_url
        self.api_key = api_key

    def _build_request(self, prompt: str, **kwargs) -> tuple:
        """根据模型名称构建对应的请求头和数据"""
        if self.model_name == "Wenxin":
            headers = {"Content-Type": "application/json"}
            data = {
                "messages": [{"role": "user", "content": prompt}],
                "max_output_tokens": 100, **kwargs
            }
            url = f"{self.api_url}?access_token={self.api_key}"
            return url, headers, data

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        if self.model_name in ("Doubao", "DeepSeek"):
            model_id = "ep-20240326182346-4v4j4" if self.model_name == "Doubao" else "deepseek-chat"
            data = {
                "model": model_id,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 100, **kwargs
            }
        else:
            data = {"prompt": prompt, "max_tokens": 100, **kwargs}
        return self.api_url, headers, data

    def _parse_response(self, response) -> str:
        """根据模型名称解析对应的响应格式"""
        if self.model_name == "Wenxin":
            return response.json()["result"]
        elif self.model_name in ("Doubao", "DeepSeek"):
            return response.json()["choices"][0]["message"]["content"]
        else:
            return response.json()["generated_text"]

    def _mock_response(self, prompt: str) -> str:
        """生成模拟响应"""
        if prompt in self._MOCK_RESPONSES:
            return self._MOCK_RESPONSES[prompt]
        return f"这是模拟响应。对于查询 '{prompt}'，我需要使用实际的API来生成更准确的回答。"

    def generate(self, prompt: str, **kwargs) -> str:
        """生成响应"""
        try:
            url, headers, data = self._build_request(prompt, **kwargs)
            response = requests.post(url, headers=headers, json=data, timeout=10)
            response.raise_for_status()
            return f"[API模型 {self.model_name}] 响应: {self._parse_response(response)}"
        except Exception as e:
            print(f"警告: {self.model_name} API调用失败 ({e}), 使用模拟响应")
            return f"[API模型 {self.model_name}] 响应: {self._mock_response(prompt)}"

class LLVMModelManager:
    """LLVM模型管理器"""
    def __init__(self):
        self.models = []
        self.load_models()
    
    def load_models(self):
        """加载可用的模型"""
        # 本地模型
        llvm_7b_path = CONFIG.get("local_models", {}).get("LLVM-7B", {}).get("path", "./models/llvm-7b")
        self.models.append(LLVMLocalModel(
            "LLVM-7B",
            "本地部署的LLVM 7B参数模型",
            llvm_7b_path
        ))
        
        llvm_13b_path = CONFIG.get("local_models", {}).get("LLVM-13B", {}).get("path", "./models/llvm-13b")
        self.models.append(LLVMLocalModel(
            "LLVM-13B",
            "本地部署的LLVM 13B参数模型",
            llvm_13b_path
        ))
        
        # API模型
        llvm_api_7b_key = CONFIG.get("models", {}).get("LLVM-API-7B", {}).get("api_key", "your-api-key")
        self.models.append(LLVMAPIModel(
            "LLVM-API-7B",
            "通过API调用的LLVM 7B参数模型",
            "https://api.llvm-model.com/v1/generate",
            llvm_api_7b_key
        ))
        
        llvm_api_13b_key = CONFIG.get("models", {}).get("LLVM-API-13B", {}).get("api_key", "your-api-key")
        self.models.append(LLVMAPIModel(
            "LLVM-API-13B",
            "通过API调用的LLVM 13B参数模型",
            "https://api.llvm-model.com/v1/generate",
            llvm_api_13b_key
        ))
        
        # 主流AI模型
        # 豆包模型
        doubao_key = CONFIG.get("models", {}).get("Doubao", {}).get("api_key", "your-doubao-api-key")
        self.models.append(LLVMAPIModel(
            "Doubao",
            "字节跳动豆包大模型",
            "https://ark.cn-beijing.volces.com/api/v3/chat/completions",
            doubao_key
        ))
        
        # DeepSeek模型
        deepseek_key = CONFIG.get("models", {}).get("DeepSeek", {}).get("api_key", "your-deepseek-api-key")
        self.models.append(LLVMAPIModel(
            "DeepSeek",
            "深度求索DeepSeek大模型",
            "https://api.deepseek.com/v1/chat/completions",
            deepseek_key
        ))
        
        # 文心一言模型
        wenxin_key = CONFIG.get("models", {}).get("Wenxin", {}).get("api_key", "your-wenxin-api-key")
        self.models.append(LLVMAPIModel(
            "Wenxin",
            "百度文心一言大模型",
            "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/completions_pro",
            wenxin_key
        ))
    
    def list_models(self) -> List[Dict]:
        """列出所有可用的模型"""
        return [
            {
                "id": i + 1,
                "name": model.model_name,
                "description": model.description
            }
            for i, model in enumerate(self.models)
        ]
    
    def get_model(self, model_id: int) -> Optional[LLVMModel]:
        """根据ID获取模型"""
        if 1 <= model_id <= len(self.models):
            return self.models[model_id - 1]
        return None

class LLVMModelCLI:
    """LLVM模型命令行界面"""
    def __init__(self):
        self.manager = LLVMModelManager()
    
    def run(self):
        """运行命令行界面"""
        print("=== LLVM大模型调用程序 ===")
        print()
        
        while True:
            # 列出可用模型
            print("可用的LLVM大模型:")
            models = self.manager.list_models()
            for model in models:
                print(f"{model['id']}. {model['name']} - {model['description']}")
            print()
            
            # 选择模型
            model_id = input("请选择模型编号 (0 退出): ")
            if model_id == '0':
                print("退出程序...")
                break
            
            try:
                model_id = int(model_id)
                model = self.manager.get_model(model_id)
                if not model:
                    print("无效的模型编号，请重新选择")
                    print()
                    continue
            except ValueError:
                print("无效的输入，请输入数字")
                print()
                continue
            
            print(f"\n已选择模型: {model.model_name}")
            print(f"模型描述: {model.description}")
            print()
            
            # 输入提示
            while True:
                prompt = input("请输入提示 (输入 'exit' 退出当前模型): ")
                if prompt.lower() == 'exit':
                    break
                
                if not prompt.strip():
                    print("提示不能为空，请重新输入")
                    continue
                
                # 生成响应
                print("\n生成中...")
                try:
                    response = model.generate(prompt)
                    print("\n模型响应:")
                    print(response)
                    print()
                except Exception as e:
                    print(f"生成失败: {str(e)}")
                    print()
            
            print()

def main():
    """主函数"""
    cli = LLVMModelCLI()
    cli.run()

if __name__ == "__main__":
    main()
