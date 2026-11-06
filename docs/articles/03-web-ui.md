# Web 管理页面的路由与交互实现

> **这是合肥域明科技的智叟云集系统的一个采集功能。**

管理页面使用浏览器原生 API 实现导航、数据请求和控件更新。页面区域通过 data-route 标识，脚本将地址片段映射到显示区域。本文从路由、请求、文字渲染和响应式布局解释 Web 界面的实现方式。

本文对应 2026 年 11 月 6 日本地源码记录。代码标注“片段”或“节选”时仅用于说明相应结构；标注“示例”时为精简表达。文中的源文件路径相对于本地 Android 工程，本文档仓库不包含该工程。截图日期以各图说明为准。

## 📁 1. 地址片段与页面区域

navigation.js 读取 location.hash，并在路由表中查找对应页面。匹配到已知路由时显示对应区域，否则回到 overview。页面主体使用带 data-route 属性的 section，脚本遍历这些节点，根据当前路由设置 hidden 属性。

导航点击使用 history.pushState 更新地址，不重新加载整个 HTML 文档。脚本同时监听 hashchange 和 popstate，以响应地址片段变化和浏览器前进后退。路由切换后更新导航高亮、aria-current 和页面标题，再把页面滚动位置移至顶部。

显示区域已经存在于文档中，因此切换时主要改变可见性。地址片段、导航标签与正文区域通过同一路由值关联。截图裁取管理页面顶部的工作空间路径，展示页面标题在整体布局中的位置。

```javascript
const hash = location.hash.slice(1);
const route = Object.hasOwn(routes, hash)
    ? hash : 'overview';
document.querySelectorAll('[data-route]')
    .forEach(section => {
        section.hidden = section.dataset.route !== route;
    });
```

代码位置：`web/navigation.js · showRoute 片段`。

![地址片段与页面区域流程](../images/flow-3-1.png)

流程说明：读取地址片段 → 匹配路由表 → 设置可见区域 → 更新页面标题。

![版本更新页面顶部路径  2026年10月29日存档截图裁切](../images/web_breadcrumb.png)

图示：版本更新页面顶部路径  2026年10月29日存档截图裁切。页面路径与正文标题对应同一浏览器显示区域。

## 🧩 2. 请求封装与错误提示

app.js 中的 api 函数把请求路径、可选请求体和额外请求头组合为 fetch 调用。没有请求体时使用默认请求方式；存在请求体时设置 POST、Content-Type 和 JSON 字符串。响应首先尝试按 JSON 解析，再根据 response.ok 判断是否进入错误处理。

解析失败时，函数生成“服务器响应格式异常”提示。响应状态不成功时，优先使用字符串形式的 detail 字段，否则显示参数不符合要求的提示。错误对象附带 HTTP 状态码，调用方可以根据状态和文字更新页面。

网络请求、JSON 解析和页面通知属于不同步骤。服务器返回了一段文本不等于返回了可解析的 JSON，JSON 解析成功也不等于请求状态成功。下列摘录展示响应解析和失败转换；截图中的按钮与表单提示区是这类请求结果的界面位置。

```javascript
const response = await fetch(path, options);
let data;
try { data = await response.json(); }
catch { throw new Error('服务器响应格式异常'); }
if (!response.ok) throw new Error(
    typeof data.detail === 'string' ? data.detail : '请求参数不符合要求');
```

代码位置：`web/app.js · api 的等价精简示例`。

![请求封装与错误提示流程](../images/flow-3-2.png)

流程说明：发出请求 → 解析 JSON → 检查响应状态 → 显示数据或提示。

![表单按钮和输入区域  2026年10月29日存档截图裁切](../images/login_fields.png)

图示：表单按钮和输入区域  2026年10月29日存档截图裁切。请求结果由脚本转换为页面提示，按钮本身不代表请求已经成功。

## 🔧 3. 文本写入与控件反馈

页面提示使用 textContent 写入节点，正文预览也使用 textContent 显示字符串。字符串中的尖括号在此路径下作为文字显示，不会被当作 HTML 标签解释。模板字符串生成其他页面片段时，app.js 提供 escapeText 转义字符。

toast 函数设置提示内容、错误样式和可见性，并在指定时间后隐藏。详情窗口显示正文时使用独立的 answer-body 节点，避免把长文本与页面结构拼接在一起。更新一个数据字段时，仅替换对应节点的内容。

控件状态另由 disabled、hidden 和 classList 等属性表达。禁用按钮、隐藏区域和改变颜色是不同的显示操作，不能互相替代。下列片段是正文显示的写入方式；截图为详情窗口中正文标题与文本区域的历史记录。

```javascript
const answer = result?.answer || '';
document.getElementById('answer-body').textContent = answer;
const notice = document.getElementById('toast');
notice.textContent = message;
notice.classList.toggle('error', error);
notice.hidden = false;
```

代码位置：`web/app.js · 正文与提示显示的等价精简示例`。

![文本写入与控件反馈流程](../images/flow-3-3.png)

流程说明：取得字符串 → 定位页面节点 → 写入文本 → 更新显示属性。

![结果详情中的正文区域标签  2026年10月28日存档截图裁切](../images/result_header.png)

图示：结果详情中的正文区域标签  2026年10月28日存档截图裁切。标题和正文区域标签对应详情窗口的显示结构。

## 🖥️ 4. 桌面与手机的响应式布局

login.css 使用 CSS Grid 定义桌面登录页的双列结构，列宽比例为 46% 和 54%。左侧为介绍区域，右侧为表单区域。表单容器设置最大宽度，输入框与按钮根据容器宽度伸展，避免直接把桌面窗口宽度用于输入框。

当视口宽度不大于 760 像素时，媒体查询把布局改为单列，隐藏介绍正文和介绍页脚，并调整表单区的内边距。HTML 的 viewport 元标签要求移动浏览器按设备宽度建立视口，媒体查询由实际视口宽度触发。

响应式布局保留同一份表单 DOM，改变的是栅格和可见区域。输入框的 ID、事件监听和字段含义不随窗口宽度改变。下列 CSS 摘录对应双列转单列的规则，截图展示手机宽度下的登录表单。

```css
.login-shell {
  display: grid;
  grid-template-columns: 46% 54%;
}
@media (max-width: 760px) {
  .login-shell { grid-template-columns: 1fr; }
}
```

代码位置：`web/login.css · 样式摘录`。

![桌面与手机的响应式布局流程](../images/flow-3-4.png)

流程说明：读取视口宽度 → 匹配媒体查询 → 调整列数 → 重新排列控件。

![移动端登录表单  2026年10月29日存档截图裁切](../images/login_mobile.png)

图示：移动端登录表单  2026年10月29日存档截图裁切。表单字段保持一致，布局列数和内边距根据视口改变。

[返回项目首页](../../README.md)

© 2026 合肥域明科技。本文及所附图片保留所有权利。
