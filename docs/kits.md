# 把插件和依赖一起交接

[ZestSDK](../README.md) · [English](kits.en.md) · [工作坊源码](../examples/workshop.py)

**适用版本　ZestSDK 0.4.0 起。** 主插件是接收人要用的功能，依赖是它需要的其他插件。`.zkit` 把每个声明保留在确定版本，同一依赖只放一份。收件人可以离线预览，无需先安装主程序。

## 作者打包

在干净的 SDK 目录操作。示例会生成三个 `.zplug`。这里交给舞台监督的只有排练助手和拍点接口。

```bash
python3 -m examples.workshop
python3 -m zestsdk kit band.zkit setlist.zplug --with tempo.zplug
python3 -m zestsdk inspect band.zkit --json
```

预期有两个条目。`workshop/tempo` 在前，`workshop/setlist` 在后。排练助手允许拍点接口的版本从 1.0.0 起、不含 2.0.0。这个包中带的是确定的 **1.0.0** 及其内容摘要。另一个插件 `workshop/aurora` 没有被选中。

- 每件主插件直接列在输出文件名后，每件依赖各用一次 `--with`。依赖的依赖也要列出，共用的只列一次。
- 所有输入均为本机 `.zplug`。最多 64 件，组合总大小不超过 1,000,000 字节。私有声明、未用的依赖、同一标识多个版本、缺件或引用不兼容会停止打包。已有输出不会被覆盖。
- 只在有分发权时交接。另附适用的许可全文、署名及必要通知。不要替他人修改许可。组合只含声明、主插件清单、格式号和内容摘要，不携带工程、素材、审核结果或安装授权。

## 收件人核对

只把 `band.zkit` 放到另一份干净的 SDK 工作目录。执行以下命令。

```bash
python3 -m zestsdk inspect band.zkit
python3 -m zestsdk preview band.zkit band.preview.html
python3 -m zestsdk catalog band.zkit
```

在预览中选择「时长换算」，把时长设为 48 秒、速度设为每分钟 100 拍。应为 **80 拍，每拍 600 毫秒**。在接口目录里能找到 `workshop/tempo#beats`，可以直接用 `--with band.zkit` 开发依赖它的新工具。

通过另外一条可信渠道索取发送方的组合内容摘要。将它作为 `inspect band.zkit --expect` 的最后一个参数可自动比对。此 SHA-256 覆盖规范化后的格式、主插件列表及插件内容，与整个文件的字节摘要分别计算。请单独核实发布者身份和再分发权。

## 多主插件和提取

```bash
python3 -m zestsdk kit stage.zkit setlist.zplug aurora.zplug --with tempo.zplug
python3 -m zestsdk preview stage.zkit layer.preview.html --plugin workshop/aurora
python3 -m zestsdk extract stage.zkit provider.zplug --plugin workshop/tempo
python3 -m zestsdk check provider.zplug
```

有多个主插件时，预览和提取用 `--plugin` 指定完整标识。提取写出一份单件包，它的下游依赖仍需另外提供。请使用兼容版本，避免混装。

## 在支持组合的 ZestLab 内测版使用

1. 到「社区 → 插件中心 → 接收组合」，打开 `.zkit`。逐件检查功能、数据范围、声明、依赖、摘要和本机影响。先用合成数据预览。
2. 新版本需手动提交和审核。逐项确认安装、启用、升级或回退，最终确认前可取消。已通过的审核记录会保留。
3. 同一组互相依赖的版本统一变更。若与其他已启用项冲突、核对后状态发生变化或涉及正在使用的演出锁，保持原有组合。请先核对提示。需要回退时，可选择先前已保存且仍获许可的组合，按同样步骤操作。
4. 独立工具在「我的工具」打开。已保存工程的绑定不会自动改版。若同时收到 `.zshare`，先接收为复刻工程，再从该工程核对匹配的组合。演出前仍要亲自确认版本、锁定并排练。

<a name="assistant"></a>
## 交给 AI 助手的提示词

```text
请在当前 ZestSDK 目录，用 setlist.zplug 作主插件、tempo.zplug 作依赖。
先核对各自的许可和依赖链。如果有私有项、缺件或版本冲突，列清原因并停下。
用 kit 生成新的 band.zkit，再从组合单独进行 inspect、catalog、preview。
请写出每件的角色、版本、内容摘要和所需能力，另列组合内容摘要。
用 48 秒、每分钟 100 拍核对预览，标清实际看过的结果。不要安装、上传或改动许可。
```
