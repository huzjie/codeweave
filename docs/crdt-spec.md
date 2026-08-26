# CRDT 内核规范

## RGA 文本 CRDT

### 数据结构

每个字符是一个节点，携带：
- `id = (site_id, seq)`：全局唯一身份
- `ts = (seq, site_id)`：Lamport 时间戳，用于排序
- `value`：字符内容
- `deleted`：墓碑标记
- `children`：直接插入其后的子节点集合

根节点 `ROOT_ID` 是虚拟头。

### 插入

`insert_text_after(parent, text, site, base_seq)`：
- 每个字符以 `(site, base_seq+i)` 为 id 顺序挂到 parent（及前一字符）之后
- 幂等：已存在的节点跳过（重复投递安全）

### 删除

`delete_range(index, length)` 只打墓碑，不删结构 —— 保证并发插入不被误删。

### 线性化

`children` 按 `(ts 降序, site, seq)` 排序做**前序遍历**，得到确定性顺序。
并发插入同一位置时，时间戳更大者靠前，任意副本收敛到相同结果。

### 乱序投递

若操作的 parent 尚未到达，操作进入 `pending` 缓冲；每次插入/合并后 flush，
父节点到位即自动集成。

## 版本向量

- `a <= b`：a 的所有事件都发生在 b 之前
- `concurrent(a, b)`：二者存在并发事件

## LWW 寄存器

时间戳更大者胜；相同则以 site_id 字典序裁决（确定性全序）。
