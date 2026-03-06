# 火山引擎即梦文生图 Python SDK

调用火山引擎即梦AI的文生图3.1接口生成图片。

## 功能

- 中文提示词生成图片
- 支持多种尺寸比例: 1:1, 16:9, 9:16, 3:4, 4:3
- 异步任务提交与结果查询
- 返回Base64图片数据

## 安装

```bash
pip install volcengine requests
```

## 使用方法

### 1. 配置AK/SK

有两种方式配置凭据：

**方式一：环境变量**
```bash
export VOLC_ACCESSKEY=你的AccessKeyID
export VOLC_SECRETKEY=你的SecretAccessKey
```

**方式二：配置文件**
创建 `~/.volc/credentials` 文件：
```
[default]
access_key_id = 你的AccessKeyID
secret_access_key = 你的SecretAccessKey
```

### 2. 运行

```bash
python jimeng.py "一只可爱的小橘猫" 1:1
```

参数：
- 第一个参数：提示词（必填）
- 第二个参数：尺寸比例（可选，默认1:1）

### 3. 作为模块调用

```python
from jimeng import generate_image

result = generate_image("一只可爱的小橘猫", "1:1")
if result.get("success"):
    print(f"图片URL: {result['image_url']}")
else:
    print(f"错误: {result['error']}")
```

## 获取AK/SK

1. 登录 [火山引擎控制台](https://console.volcengine.com/)
2. 开通「即梦AI」或「智能视觉」产品
3. 在「访问控制」→「API访问密钥」创建AK/SK

**注意**：需要在即梦AI产品中开通API调用权限，普通的AK可能没有权限。

## 示例

```bash
# 生成1:1正方形图片
python jimeng.py "星空下的海滩" 1:1

# 生成16:9横版图片
python jimeng.py "赛博朋克城市" 16:9

# 生成9:16竖版图片
python jimeng.py "可爱的小猫" 9:16
```

## License

MIT
