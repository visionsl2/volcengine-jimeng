# 火山引擎即梦文生图 Skill

调用火山引擎即梦AI的文生图3.1接口生成图片。

## 触发条件

用户说：
- "生成图片"
- "文生图"
- "即梦"
- "用AI画图"
- "画一个xxx"

## 前置要求

需要在环境变量中配置：
- `VOLC_ACCESSKEY` - Access Key ID
- `VOLC_SECRETKEY` - Secret Access Key (注意是VOLC_SECRETKEY，不是VOLC_SECRET_KEY)

或者在 `~/.volc/credentials` 文件中配置。

## API参数

- 接口：CVProcess
- req_key: jimeng_t2i_v31 (文生图3.1)
- 支持的尺寸：1:1, 16:9, 9:16, 3:4, 4:3

## 使用示例

```
用户: 画一只可爱的小猫
助手: 好的，我来帮你生成一只可爱的小猫～
[调用API]
生成完成！这是你的图片: [图片URL]
```

## 文件

- jimeng.py - 主程序
