### PcieRxStreamSegmentFork

这个模块的作用，是把 PCIe RX 进来的一个 beat 做解析和分流。模块接收 `PcieRxBeat`，对其中携带的 TLP header 和 payload 进行拆解，然后把同一拍里的信息分别送往不同的下游路径，主要包括：

- 把 payload 写请求广播到 4 个通道的存储写队列 `tlpRawBeatDataStorageWriteReqPipeOutVec`
- 额外给 completer 路径单独再送一份 payload 写请求 `tlpRawBeatDataStorageWriteReqForCompleterPipeOut`
- 解析 header，生成内存读写请求输出 `memReadWriteReqTlpVecPipeOut`
- 把 completion TLP 按目标通道分流到 `cpltTlpVecPipeOutVec[0..3]`
- 统计当前 beat 对应的 PCIe RX flow control 释放量，通过 `rxFlowControlReleaseReqPipeOut` 输出

从实现方式上看，这个模块不是传统单寄存器编码的 FSM，而是一个带输入缓存和中间流水级的两阶段分发器：

1. 第一级接收一个 RX beat，计算 payload 存储写请求、生成调度信息，并计算 credit 释放量
2. 第二级根据第一级保存的调度信息，对 TLP header 做进一步分类，并投递到 mem/cplt 等不同输出队列

输入：

- `CLK`：时钟信号
- `RST_N`：低电平复位
- `pcieRxPipeIn_enq_data[1575:0]`：输入的 PCIe RX beat 数据
- `EN_pcieRxPipeIn_enq`：输入 beat 入队使能
- `EN_tlpRawBeatDataStorageWriteReqPipeOutVec_[0..3]_deq`：4 个 payload 广播队列的出队使能
- `EN_tlpRawBeatDataStorageWriteReqForCompleterPipeOut_deq`：completer 专用 payload 写请求队列的出队使能
- `EN_memReadWriteReqTlpVecPipeOut_deq`：内存读写请求队列的出队使能
- `EN_cpltTlpVecPipeOutVec_[0..3]_deq`：4 个 completion 输出队列的出队使能
- `EN_rxFlowControlReleaseReqPipeOut_deq`：flow control 释放请求队列的出队使能

输出：

- `RDY_pcieRxPipeIn_enq`：输入队列可接收新 beat 时为高
- `pcieRxPipeIn_notFull`：输入缓存未满标志
- `tlpRawBeatDataStorageWriteReqPipeOutVec_[0..3]_first[1034:0]`：广播到 4 个通道的数据存储写请求。每项都携带同一份 `{storageWriteAddrReg, payload[1575:552]}` 信息
- `tlpRawBeatDataStorageWriteReqPipeOutVec_[0..3]_notEmpty`：对应广播队列非空标志
- `tlpRawBeatDataStorageWriteReqForCompleterPipeOut_first[1034:0]`：给 completer 路径的 payload 写请求，内容与广播队列一致
- `tlpRawBeatDataStorageWriteReqForCompleterPipeOut_notEmpty`：completer payload 队列非空标志
- `memReadWriteReqTlpVecPipeOut_first[284:0]`：解析后的 memory read / memory write 请求 TLP 信息
- `memReadWriteReqTlpVecPipeOut_notEmpty`：内存读写请求队列非空标志
- `cpltTlpVecPipeOutVec_[0..3]_first[170:0]`：按通道分流后的 completion TLP 信息
- `cpltTlpVecPipeOutVec_[0..3]_notEmpty`：对应 completion 队列非空标志
- `rxFlowControlReleaseReqPipeOut_first_*`：flow control 释放请求，实际由 6 个 16-bit 字段组成，用于表示本 beat 可释放的不同 credit 统计值
- `rxFlowControlReleaseReqPipeOut_notEmpty`：flow control 释放请求队列非空标志
- 所有 `RDY_*_first` / `RDY_*_deq` / `RDY_*_notEmpty`：对应 Bluespec pipe/FIFO 风格接口的 ready 信号

状态机设计：

这个模块可以按“输入处理级 + header 分发级”来理解，而不是按显式枚举状态来理解。

- 阶段一：`RL_calcRxBeatMetaAndForkPayloadStorageAndReleasePcieRxFlowCredit`
  - 从 `pcieRxPipeInQueue` 取出一个 RX beat
  - 生成 payload 存储写请求，同时广播到 4 个通道，并额外送一份给 completer 路径
  - 递增 `storageWriteAddrReg`，为当前 beat 分配存储地址
  - 计算并输出 RX flow control release 请求
  - 提取后续 header 分发所需的中间信息，写入 `dispatchTlpInfoPipelineQueue`

- 阶段二：`RL_dispatchTlpHeader`
  - 从 `dispatchTlpInfoPipelineQueue` 取出一级生成的调度信息
  - 识别 TLP 类型，决定该 TLP 是进入 `memReadWriteReqTlpVecPipeOut`，还是进入某个 `cpltTlpVecPipeOutVec[i]`
  - 对 completion 类型报文，根据解析出的通道号路由到 4 个 completion 输出队列中的一个

可以把它看成一个 2-stage pipeline：

- Stage 1 负责“吃掉一个 beat 并复制 payload”
- Stage 2 负责“根据 header 做分类和定向投递”

工作原理：

1. 上游通过 `pcieRxPipeIn_enq_data + EN_pcieRxPipeIn_enq` 向模块送入一个 PCIe RX beat；当 `RDY_pcieRxPipeIn_enq` 为高时表示可以接收
2. 模块先把输入 beat 缓存在内部输入 FIFO 中，避免输入与后续多路分发逻辑直接形成组合路径
3. 第一级规则触发时，会同时做三件事：
   - 为当前 beat 分配一个新的 `storageWriteAddrReg`
   - 从 beat 中截取 payload 区域，构造写入请求，广播到 4 个下游数据存储通道
   - 再构造一份相同的 payload 写请求，送往 completer 专用路径
4. 同一个阶段里，还会从 beat 中抽取 TLP 头部相关字段，形成一个中间调度包 `dispatchTlpInfoPipelineQueue`
5. 模块同时根据当前 beat 的长度、byte count 等信息，计算应释放的 RX flow control credit，并压入 `rxFlowControlReleaseReqPipeOut`
6. 第二级规则从中间调度包中恢复出 TLP 类型、地址、tag、通道号等关键信息
7. 如果该 TLP 属于 memory read / write 请求，则压入 `memReadWriteReqTlpVecPipeOut`
8. 如果该 TLP 属于 completion，则根据解析出来的目标通道，把它压入 `cpltTlpVecPipeOutVec[0]` 到 `cpltTlpVecPipeOutVec[3]` 中的一个
9. 各输出都是独立 FIFO，只有在对应输出队列可接收数据时，相关规则才会继续推进，因此模块天然支持下游反压

实现特征：

- 输入 beat 先入队，再分两级处理，时序上更容易收敛
- payload 与 header 的处理路径解耦：payload 直接复制并广播，header 经过中间流水级后再分类
- completion 采用按通道分流的方式输出，便于下游每个通道分别消费
- `storageWriteAddrReg` 每接收并处理一个 beat 增加一次，用于给 payload 存储写请求提供地址标签

### 验证目标

主要验证这个分流模块的功能正确性：

1. 验证输入握手逻辑正确，`pcieRxPipeIn_enq` 只在可接收时成功进入内部队列
2. 验证每接收一个 beat，都会产生 4 份广播 payload 写请求和 1 份 completer 专用 payload 写请求
3. 验证 5 份 payload 写请求的数据内容一致，且都带有正确的 `storageWriteAddrReg`
4. 验证 `storageWriteAddrReg` 会随每个成功处理的 beat 单调递增
5. 验证 memory read / memory write 类型 TLP 能正确进入 `memReadWriteReqTlpVecPipeOut`
6. 验证 completion 类型 TLP 会根据通道号正确进入 `cpltTlpVecPipeOutVec[0..3]` 中唯一一个目标队列
7. 验证非 completion TLP 不会错误地写入 completion 输出队列
8. 验证 flow control release 请求会随每个输入 beat 产生，且 credit 统计结果与 beat 内容匹配
9. 验证下游任一路径反压时，模块不会丢包、乱序，也不会产生多发或漏发
10. 验证复位后内部输入队列、中间流水队列和各输出队列都回到空状态

不需要重点验证波形美观性或物理实现相关问题，重点是：

- 分流是否正确
- 各输出是否一一对应
- 背压下是否仍保持功能正确

### 其他

所有的文档和注释都用中文编写。

### bug分析

在 bug 分析时，请优先参考源码：

- `examples/PcieSegFork/mkPcieRxStreamSegmentFork.v`

建议重点关注以下几类问题：

- 输入 beat 被接受后，是否真的向 4 个广播通道和 completer 通道都各发送了一份 payload 写请求
- `dispatchTlpInfoPipelineQueue` 中保存的中间字段是否完整，是否会导致第二级分类错误
- completion 的目标通道解析是否正确，是否存在发错队列或多队列同时发出的情况
- `memReadWriteReqTlpVecPipeOut` 与 `cpltTlpVecPipeOutVec` 的分类条件是否互斥且完整
- 反压条件下两个规则的触发条件是否会导致停顿、丢事务或 credit 释放异常
