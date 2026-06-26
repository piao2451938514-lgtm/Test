# 各编程语言审查要点

> 不同编程语言有各自的特点和常见问题，这里列出主要语言的特殊审查要点。

---

## Python 审查要点

### 安全性
- [ ] 避免使用 eval、exec、compile
- [ ] 避免使用 pickle 加载不可信数据
- [ ] 检查 subprocess 调用是否使用 shell=True
- [ ] 检查 os.system、os.popen 的使用
- [ ] Django/Flask 模板中是否自动转义
- [ ] SQL 查询是否使用 ORM 或参数化
- [ ] secrets 模块替代 random 用于安全场景

### 常见Bug
- [ ] 可变默认参数（def func(x=[]):）
- [ ] 迭代时修改列表
- [ ] 全局变量使用不当
- [ ] 整数除法（Python 2 vs 3）
- [ ] 编码问题（str vs bytes）
- [ ] 循环变量泄露

### 性能
- [ ] 列表推导 vs for 循环
- [ ] 生成器的使用
- [ ] 字典/集合查找 vs 列表查找
- [ ] 字符串拼接效率
- [ ] 合理使用内置函数和标准库

### 最佳实践
- [ ] 使用 with 语句管理资源
- [ ] 使用上下文管理器
- [ ] 合理使用装饰器
- [ ] 类型注解（Type Hints）
- [ ] 使用 dataclass 或 pydantic
- [ ] 虚拟环境管理依赖

---

## JavaScript / TypeScript 审查要点

### 安全性
- [ ] 避免 innerHTML、outerHTML（XSS风险）
- [ ] 检查 eval、setTimeout(string)、setInterval(string)
- [ ] 检查 document.write 的使用
- [ ] 跨域请求是否安全
- [ ] localStorage/sessionStorage 是否存储敏感信息
- [ ] CSRF 防护是否到位

### 常见Bug
- [ ] 变量作用域问题（var vs let/const）
- [ ] 类型强制转换的坑（== vs ===）
- [ ] this 指向问题
- [ ] 异步代码错误处理
- [ ] 闭包中的循环变量
- [ ] 浮点数精度问题

### 性能
- [ ] 避免频繁操作 DOM
- [ ] 合理使用防抖/节流
- [ ] 事件委托
- [ ] 内存泄露（事件监听未移除）
- [ ] 合理使用 requestAnimationFrame

### TypeScript 特殊
- [ ] 类型定义是否准确
- [ ] any 类型使用是否合理
- [ ] 泛型使用是否恰当
- [ ] 类型守卫是否完善

---

## Java 审查要点

### 安全性
- [ ] SQL 注入风险（Statement vs PreparedStatement）
- [ ] XSS 防护（输出编码）
- [ ] 反序列化漏洞
- [ ] 加密算法安全性
- [ ] 随机数安全性（SecureRandom）
- [ ] 文件路径遍历漏洞

### 常见Bug
- [ ] 空指针异常（NullPointerException）
- [ ] 并发问题（线程安全）
- [ ] 资源未关闭（流、连接）
- [ ] equals/hashCode 未同时重写
- [ ] 字符串比较用 == 而非 equals
- [ ] 数组越界

### 性能
- [ ] 字符串拼接（+ vs StringBuilder）
- [ ] 集合选择是否恰当
- [ ] 初始化容量设置
- [ ] 避免不必要的对象创建
- [ ] 合理使用缓存

### 最佳实践
- [ ] try-with-resources
- [ ] Optional 处理 null
- [ ] Stream API 合理使用
- [ ] 不可变对象设计
- [ ] 合理使用设计模式

---

## Go 审查要点

### 安全性
- [ ] 命令注入风险（exec.Command）
- [ ] 路径遍历漏洞
- [ ] SQL 注入
- [ ] TLS 配置是否安全
- [ ] 随机数安全性

### 常见Bug
- [ ] nil pointer dereference
- [ ] goroutine 泄露
- [ ] channel 使用不当
- [ ] 竞态条件（race condition）
- [ ] error 未检查
- [ ] defer 顺序问题

### 性能
- [ ] 避免不必要的内存分配
- [ ] 合理使用缓冲
- [ ] 池化技术（sync.Pool）
- [ ] 并发控制
- [ ] 字符串处理效率

### 最佳实践
- [ ] 错误处理模式
- [ ] 接口设计
- [ ] 并发模式
- [ ] 错误包装
- [ ] context 传递

---

## SQL / 数据库审查要点

### 安全性
- [ ] SQL 注入风险
- [ ] 权限控制是否合理
- [ ] 敏感数据加密存储
- [ ] 审计日志是否完善

### 性能
- [ ] 是否正确使用索引
- [ ] 是否有全表扫描
- [ ] 查询是否需要优化
- [ ] 是否有 N+1 查询问题
- [ ] 事务范围是否合适

### 设计
- [ ] 表结构设计是否合理
- [ ] 范式是否合适
- [ ] 约束是否完善
- [ ] 扩展性是否考虑

---

## 前端 React / Vue 审查要点

### React 特殊
- [ ] 组件拆分是否合理
- [ ] useState 使用是否恰当
- [ ] useEffect 依赖是否完整
- [ ] 是否有不必要的重渲染
- [ ] key 属性是否正确
- [ ] 内存泄露（事件监听、定时器）

### Vue 特殊
- [ ] 组件设计是否合理
- [ ] 响应式数据是否正确
- [ ] watch/computed 使用是否恰当
- [ ] v-for key 是否正确
- [ ] 生命周期使用是否合理

### 通用前端
- [ ] 状态管理是否合理
- [ ] 组件通信方式是否恰当
- [ ] 错误边界是否完善
- [ ] 性能优化是否到位
- [ ] 可访问性（a11y）
- [ ] 国际化支持
