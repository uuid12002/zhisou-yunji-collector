# 测试验证与 Android 构建产物管理

> **这是合肥域明科技的智叟云集系统的一个采集功能。**

项目将测试文件、构建程序和输出目录分别组织。测试检查指定输入下的程序表现，构建程序把源码转换为 APK 并记录文件信息。本文说明版本字段、资源编译、产物记录和页面测试的实现关系。

本文对应 2026 年 11 月 6 日本地源码记录。代码标注“片段”或“节选”时仅用于说明相应结构；标注“示例”时为精简表达。文中的源文件路径相对于本地 Android 工程，本文档仓库不包含该工程。截图日期以各图说明为准。

## 📁 1. 版本名称与版本编号

Android 工程同时使用 versionName 和 versionCode。versionName 是可读版本字符串，versionCode 是整数编号。主目录 app/build.gradle 声明 0.12.2 和 31；tools/build_apk.py 中的默认构建值与其对应，并允许通过环境变量覆盖。

项目中另有开发工作区，其版本声明分别包括 0.12.3 与 108、0.12.7 与 112。目录名、README 标题和 APK 内部版本不是同一个数据来源。确认一个文件属于哪个构建，需要读取该文件的元数据或配套构建记录。

管理页面的版本更新区域显示版本名称、编号、文件大小和时间。截图记录的是 2026年10月29日的界面，图中的 0.9.9 是该记录的历史版本。下列代码只列出本地主目录构建默认值，不代表当前手机安装状态。

```python
VERSION = os.environ.get('ZHISOU_VERSION', '0.12.2')
VERSION_CODE = os.environ.get('ZHISOU_VERSION_CODE', '31')
BUILD_LABEL = os.environ.get('ZHISOU_BUILD_LABEL', '')
```

代码位置：`tools/build_apk.py · 构建输入摘录`。

![版本名称与版本编号流程](../images/flow-5-1.png)

流程说明：读取版本配置 → 执行构建 → 写入文件信息 → 显示版本字段。

![版本列表字段  2026年10月29日存档截图裁切](../images/web_release.png)

图示：版本列表字段  2026年10月29日存档截图裁切。历史界面中的版本值与本地源码声明分别对应各自记录。

## 🧩 2. 资源与 Java 文件的编译

tools/build_apk.py 使用 Android SDK 工具和 JDK 编译工程。资源目录先经 aapt2 compile 处理，再由 aapt2 link 关联 Android 平台资源和清单。Java 文件由 javac 编译成 class 文件，之后使用 D8 转换成 Android 使用的 DEX 文件。

构建程序把源码复制到工具工作目录中处理。脚本注释说明该步骤用于处理 Windows aapt2 对 Unicode 工作路径的兼容问题。Java 源文件通过参数文件传入编译器，脚本用 UTF-8 保存参数文件与相关文本。

资源编译与 Java 编译分别处理不同输入，结果进入同一应用包。任一子进程返回失败时，subprocess.run 的 check=True 会使构建过程抛出异常。下面摘录统一调用外部工具的封装；截图为管理页面选择安装包的控件。

```python
def run(args):
    subprocess.run(
        [str(a) for a in args],
        check=True,
        env=env, cwd=BUILD
    )
```

代码位置：`tools/build_apk.py · 工具调用函数`。

![资源与 Java 文件的编译流程](../images/flow-5-2.png)

流程说明：编译资源 → 编译 Java → 生成 DEX → 组装应用包。

![安装包文件选择控件  2026年10月29日存档截图裁切](../images/web_upload.png)

图示：安装包文件选择控件  2026年10月29日存档截图裁切。文件选择发生在产物生成之后，界面控件本身不执行源码编译。

## 🔧 3. 文件摘要与构建记录

构建完成后，程序把 APK 复制到 dist 目录，计算文件字节的 SHA-256 摘要，并写入同名的 .sha256 文件。摘要记录以摘要字符串和文件名组成，可用于比较两个文件是否具有相同字节内容。文件名相同并不能替代字节比较。

脚本还写出 build-info JSON，其中包含 APK 名称、字节数、版本和 SDK 等字段。文件大小通过 stat().st_size 取得，摘要通过读取最终输出文件计算。记录面向具体产物，而不是只保存一条“构建成功”文字。

构建记录中的 physical_device_tested 字段默认写为 false，说明构建产物与真机验证是分别记录的事项。文件存在、结构可读取和实际页面能运行需要各自的验证结果。截图中的文件大小和摘要位置对应产物层面的信息。

```python
sha = hashlib.sha256(output.read_bytes()).hexdigest()
size = output.stat().st_size
record = {"apk": output.name, "sha256": sha,
          "bytes": size, "version": VERSION}
text = json.dumps(record, ensure_ascii=False, indent=2)
```

代码位置：`tools/build_apk.py · 产物记录的等价精简示例`。

![文件摘要与构建记录流程](../images/flow-5-3.png)

流程说明：读取最终文件 → 计算字节摘要 → 读取文件大小 → 保存构建记录。

![文件大小与 SHA256 字段  2026年10月29日存档截图裁切](../images/web_digest.png)

图示：文件大小与 SHA256 字段  2026年10月29日存档截图裁切。摘要说明文件内容的一致性，版本字段说明文件的构建标识。

## 🖥️ 4. 页面请求测试与结果解释

项目使用 pytest 和 FastAPI TestClient 编写服务测试。测试函数通过 tmp_path 获得独立临时目录，再创建测试应用。TestClient 向应用发出请求并返回响应对象，断言可以检查状态码、响应头和返回文本。该过程不需要在公网启动服务。

以登录页面为例，最小检查可以验证 GET /login 返回 200，并确认页面包含预期的表单标识。状态码测试检查页面请求，字符串断言检查指定标记存在；两项断言都不能代替浏览器渲染检查。页面排版还需要核对控件布局、文字换行和不同视口。

下面示例沿用项目的应用工厂与临时目录测试结构，只检查页面入口和表单标记。截图展示被检查页面的实际存档外观。测试结果应与测试范围一起记录，源码测试、安装包构建和手机界面检查分别形成证据。

```python
def test_login_page(tmp_path):
    app = create_app(tmp_path, "x" * 32)
    with TestClient(app) as client:
        response = client.get("/login")
        assert response.status_code == 200
        assert 'id="login-form"' in response.text
```

代码位置：`tests/test_admin_auth.py 的测试结构 · 页面检查示例`。

![页面请求测试与结果解释流程](../images/flow-5-4.png)

流程说明：创建临时目录 → 请求页面 → 断言响应内容 → 核对界面显示。

![被检查的页面表单  2026年10月29日存档截图裁切](../images/login_form.png)

图示：被检查的页面表单  2026年10月29日存档截图裁切。响应断言与页面截图分别记录接口表现和视觉表现。

[返回项目首页](../../README.md)

© 2026 合肥域明科技。本文及所附图片保留所有权利。
