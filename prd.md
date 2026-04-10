# PRD：基于 ROS2 的分层仿真与算法解耦系统

**文档名称**：ROS2 仿真-适配-算法三容器解耦架构 PRD  
**版本**：V1.0  
**状态**：可立项 / 可进入研发设计阶段  
**适用范围**：ROS2 导航仿真系统  
**当前范围**：**仅 ROS2，不考虑 ROS1**  
**文档目标**：指导后续系统设计、模块开发、接口统一、容器部署与验收测试

---

# 1. 项目背景

当前导航仿真系统通常将仿真、接口适配、算法紧耦合部署，导致以下问题：

1. **仿真器与算法耦合严重**
   - 仿真环境改动会影响算法运行
   - 算法升级会牵动仿真镜像与部署链路

2. **接口边界不清晰**
   - 仿真原始数据、标准 ROS topic、算法输入之间缺乏统一契约
   - Topic 命名、QoS、TF、时间基准容易混乱

3. **部署与运维成本高**
   - 不利于容器化
   - 不利于多实例扩展
   - 不利于后续从仿真切换到真机

4. **演进路径不稳定**
   - 当前需求是仿真，但未来可能接入真实硬件、非 ROS 控制器、跨网络控制场景
   - 如果架构一开始边界设计不合理，后续改造成本高

因此，需要建设一套**分层清晰、职责明确、容器化友好、面向长期演进**的 ROS2 仿真系统架构。

---

# 2. 项目目标

本项目目标是建设一套基于 ROS2 的三层解耦式仿真系统：

- **sim-core**：纯仿真层
- **adapter-gateway**：接口适配与标准化层
- **algo-stack**：导航算法层

实现以下能力：

1. **仿真端零算法**
   - 仿真容器只负责物理仿真、传感器模拟、执行器响应
   - 不承载 Nav2、SLAM、定位、规划等算法

2. **算法端不感知仿真器实现**
   - 算法仅依赖标准 ROS2 接口
   - 算法不直接订阅 Gazebo / gz 原生 topic

3. **标准化中间接口**
   - adapter 层统一输出标准 ROS2 topic、TF、clock、service
   - 屏蔽仿真器差异，为后续真机接入预留能力

4. **支持容器化部署**
   - 各层独立 Docker 镜像
   - 支持独立构建、发布、升级、回滚

5. **支持 headless 运行**
   - 仿真核心可不带 GUI 运行
   - 适合 PC/服务器部署

6. **支持后续扩展**
   - 多实例
   - 跨主机通信
   - 非 ROS 接入
   - 真机替换仿真
   - 后续 ROS1 兼容层接入

---

# 3. 产品定位

本系统不是一个“完整机器人产品应用”，而是一个**标准化仿真运行底座**，用于支持：

- 导航算法开发
- SLAM 验证
- 路径规划与避障验证
- 算法回归测试
- 接口联调
- 仿真到真机的过渡开发

---

# 4. 用户与使用场景

## 4.1 目标用户
- 机器人算法工程师
- ROS2 平台工程师
- 仿真开发工程师
- 系统集成工程师
- 测试验证工程师

## 4.2 核心使用场景
1. 在 PC/服务器上启动一个 headless 仿真环境
2. adapter 层将仿真器输出整理为标准 ROS2 机器人接口
3. algo 层运行 Nav2 / SLAM / 定位等算法
4. 算法通过 `/cmd_vel` 输出控制指令
5. 仿真器根据控制命令更新机器人状态并返回传感器数据
6. 测试人员对系统进行录包、回放、参数调优、问题复现

---

# 5. 范围定义

---

## 5.1 本期范围（In Scope）

### A. 架构层
- 三容器架构建设：
  - sim-core
  - adapter-gateway
  - algo-stack

### B. 仿真能力
- Headless 运行
- 机器人模型加载
- 基础物理仿真
- 2D LiDAR、IMU、Odom、JointState 支持
- `/cmd_vel` 控制输入

### C. ROS2 接口标准化
- 标准 topic 输出
- TF 树组织
- `/clock` 统一
- QoS 显式配置
- 命名空间与实例隔离策略

### D. 算法运行
- Nav2
- 可选 AMCL / SLAM Toolbox
- 算法生命周期管理
- 参数配置管理

### E. 运维能力
- Docker 化
- 健康检查
- 基础日志
- rosbag2 录包回放
- 可扩展到多实例部署

---

## 5.2 不在本期范围（Out of Scope）

- ROS1 支持
- 真机驱动接入
- 非 ROS 控制器正式接入
- Web 控制台
- 云端调度平台
- 可视化 UI 平台
- 高保真 3D 视觉展示系统
- 多机器人协同
- 分布式任务调度
- 实时内核优化
- 安全认证系统
- 商业级权限系统

---

# 6. 核心设计原则

1. **职责单一**
   - 仿真、适配、算法分别负责各自领域，不越权

2. **接口稳定**
   - 算法只依赖稳定标准接口，不依赖仿真器细节

3. **可替换性**
   - 后续可替换仿真器或底层驱动，不影响算法

4. **可运维性**
   - 支持容器独立构建、升级、回滚、监控

5. **可扩展性**
   - 后续可以平滑增加真机、ROS1、非 ROS 协议、跨网络网关

6. **先标准化，再优化**
   - 先保证边界清晰和系统稳定，再逐步优化性能

---

# 7. 总体架构

```text
┌────────────────────────────────────────────┐
│                 algo-stack                 │
│ Nav2 / AMCL / SLAM / Planner / Controller │
│ 只依赖标准 ROS2 接口                        │
└────────────────────────────────────────────┘
                     ▲
                     │ 标准 ROS2 topic / tf / clock / service
                     ▼
┌────────────────────────────────────────────┐
│              adapter-gateway               │
│ ros_gz_bridge / TF / remap / QoS / adapter │
│ 将仿真原始接口标准化为机器人标准接口        │
└────────────────────────────────────────────┘
                     ▲
                     │ 仿真原始 topic / service / state
                     ▼
┌────────────────────────────────────────────┐
│                  sim-core                  │
│ Gazebo Sim / physics / sensors / actuators│
│ 纯仿真，不承载任何导航算法                  │
└────────────────────────────────────────────┘
```

---

# 8. 容器职责定义

---

## 8.1 sim-core 容器

### 目标
提供**纯仿真能力**，包括世界、机器人、物理、传感器、执行器。

### 输入
- 来自 adapter 的底层控制指令（最终映射到仿真控制输入）

### 输出
- 传感器原始数据
- 机器人状态
- 仿真时间
- world/model 状态

### 包含内容
- Gazebo Sim（或等价 headless 仿真引擎）
- world 文件
- robot model（URDF/SDF）
- LiDAR 插件
- IMU 插件
- Odom/关节状态插件
- DiffDrive/Ackermann/Omni 控制插件（按机器人类型）
- 仿真 reset/pause/unpause 能力

### 明确不包含
- Nav2
- SLAM
- AMCL
- map_server
- TF 标准化逻辑
- QoS 治理
- ros_gz_bridge
- topic 命名治理
- 任何业务逻辑

### 产出要求
- 能以 headless 模式运行
- 能稳定生成 2D 导航所需基础数据
- 能被 adapter 层接入

---

## 8.2 adapter-gateway 容器

### 目标
将仿真器输出转化为**标准 ROS2 机器人接口**，并将上层算法控制指令映射回仿真输入。

### 输入
- sim-core 原始输出
- algo-stack 的标准控制指令

### 输出
- 面向算法层的标准 topic / tf / clock / service
- 面向仿真层的控制与管理调用

### 包含内容
- `ros_gz_bridge`
- `robot_state_publisher`
- `static_transform_publisher`
- topic remap 规则
- QoS 配置
- `cmd_vel` 适配
- sensor adapter（scan/odom/imu/joint_states）
- TF 构建和治理
- 诊断与健康检查
- 将来预留：
  - Zenoh / DDS Router
  - gRPC / ZeroMQ / REST 管理接口
  - 真机驱动适配模式

### 明确不包含
- Nav2 主算法
- SLAM/定位/规划
- world 物理推进
- 仿真插件开发本体
- 产品业务逻辑

### 核心职责
adapter-gateway 是全系统的**标准契约层**。

---

## 8.3 algo-stack 容器

### 目标
承载导航相关 ROS2 算法栈，不感知底层仿真器实现。

### 输入
- 标准 `/scan` `/odom` `/imu/data` `/tf` `/clock`

### 输出
- 标准 `/cmd_vel`
- 算法相关状态 topic

### 包含内容
按实际模式二选一或组合：

#### 模式A：定位导航
- Nav2
- AMCL
- map_server
- planner/controller
- behavior tree

#### 模式B：建图导航
- SLAM Toolbox
- Nav2（建图完成后可切换）
- 任务逻辑

### 明确不包含
- 仿真器
- Gazebo 原始消息
- ros_gz_bridge
- TF 修补逻辑
- 驱动兼容逻辑
- 非 ROS 协议桥接

### 设计要求
- 算法与仿真器完全解耦
- 只认标准 ROS2 接口

---

# 9. 标准接口定义

---

## 9.1 核心 Topic 约定

### 输入给 algo-stack
| Topic | 类型 | 来源 | 说明 |
|---|---|---|---|
| `/scan` | `sensor_msgs/LaserScan` | adapter | 2D 激光雷达 |
| `/odom` | `nav_msgs/Odometry` | adapter | 机器人里程计 |
| `/imu/data` | `sensor_msgs/Imu` | adapter | IMU 数据 |
| `/joint_states` | `sensor_msgs/JointState` | adapter | 关节状态 |
| `/tf` | `tf2_msgs/TFMessage` | adapter/algo | 动态坐标变换 |
| `/tf_static` | `tf2_msgs/TFMessage` | adapter | 静态坐标变换 |
| `/clock` | `rosgraph_msgs/Clock` | adapter | 仿真时钟 |

### algo-stack 输出
| Topic | 类型 | 去向 | 说明 |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | adapter | 标准速度控制 |

---

## 9.2 可选 Topic
| Topic | 类型 | 说明 |
|---|---|---|
| `/camera/image_raw` | `sensor_msgs/Image` | 可选，后续视觉扩展 |
| `/camera/camera_info` | `sensor_msgs/CameraInfo` | 可选 |
| `/points` | `sensor_msgs/PointCloud2` | 可选，点云扩展 |
| `/diagnostics` | `diagnostic_msgs/DiagnosticArray` | 健康状态 |

---

## 9.3 管理类 Service
| Service | 说明 |
|---|---|
| `/reset_world` | 重置世界状态 |
| `/pause_physics` | 暂停仿真 |
| `/unpause_physics` | 恢复仿真 |
| `/spawn_robot` | 可选，动态加载机器人 |
| `/despawn_robot` | 可选，移除机器人 |

---

# 10. TF 规范

---

## 10.1 标准 TF 树
推荐统一为：

```text
map -> odom -> base_link -> laser
                    └-> imu_link
                    └-> camera_link（可选）
```

---

## 10.2 各节点归属
| TF 关系 | 归属 |
|---|---|
| `map -> odom` | algo-stack（定位/SLAM 产生） |
| `odom -> base_link` | adapter-gateway |
| `base_link -> laser` | adapter-gateway |
| `base_link -> imu_link` | adapter-gateway |
| `base_link -> camera_link` | adapter-gateway |

---

## 10.3 约束
- 所有 frame 命名必须固定
- 不允许仿真器内部 frame 名字直接暴露给算法
- 不允许同一机器人在不同 world 下 frame 规则不一致

---

# 11. 时间基准规范

---

## 11.1 时钟原则
- 系统统一使用 **仿真时间**
- algo-stack 全量设置 `use_sim_time=true`
- sim-core 为时钟原始源
- adapter-gateway 负责对外统一发布 `/clock`

---

## 11.2 要求
- 算法容器不得混用系统时间与仿真时间
- rosbag2 回放必须基于仿真时间
- 当仿真暂停时，算法应正确感知时钟停止推进

---

# 12. QoS 规范

QoS 必须显式配置，不能完全依赖默认值。

| Topic | 推荐 QoS |
|---|---|
| `/scan` | SensorDataQoS / BestEffort |
| `/imu/data` | SensorDataQoS / BestEffort |
| `/odom` | Reliable |
| `/joint_states` | Reliable |
| `/cmd_vel` | Reliable，depth 小 |
| `/tf` | 默认 TF 高频策略 |
| `/tf_static` | Transient Local |
| `/clock` | Reliable |

---

# 13. 功能需求

---

## 13.1 sim-core 功能需求

### F1. 世界加载
- 支持加载预定义 world
- 支持启动时指定 world 配置
- 支持默认空场景与测试场景

### F2. 机器人加载
- 支持加载标准机器人模型
- 支持以固定出生点生成
- 支持后续扩展 spawn

### F3. 传感器模拟
- 支持 2D LiDAR
- 支持 IMU
- 支持里程计状态输出
- 支持 joint state 输出

### F4. 控制响应
- 接收速度控制并驱动机器人运动
- 运动响应与 odom 更新一致

### F5. 仿真运行控制
- 支持 pause / unpause / reset

### F6. Headless 运行
- 无 GUI 条件下稳定运行

---

## 13.2 adapter-gateway 功能需求

### F7. 仿真桥接
- 将仿真器原始话题映射为标准 ROS2 话题

### F8. Topic 标准化
- 固定 topic 名称
- 统一 namespace 规则
- 统一消息契约

### F9. TF 构建
- 输出完整 TF 树
- 保证算法容器可直接消费

### F10. `/cmd_vel` 适配
- 接收标准 `/cmd_vel`
- 转换为仿真器控制输入
- 支持限幅、平滑（可配置）

### F11. QoS 管理
- 对核心 topic 进行显式 QoS 配置
- 避免跨容器不一致

### F12. 健康检查
- 检测 `/clock` 是否推进
- 检测 `/scan`、`/odom`、`/tf` 是否正常
- 检测控制链路是否可达

---

## 13.3 algo-stack 功能需求

### F13. 算法启动
- 支持一键启动导航相关节点
- 支持建图模式与定位模式切换

### F14. 定位
- 支持 AMCL 或等价 ROS2 定位能力

### F15. 建图
- 支持 SLAM Toolbox（可选）

### F16. 路径规划与控制
- 支持 Nav2 规划与控制闭环

### F17. 行为管理
- 支持 Nav2 BT 或等价行为逻辑

### F18. 参数管理
- 支持独立参数文件
- 支持参数版本化管理

---

# 14. 非功能需求

---

## 14.1 性能要求
### 基础目标
- LiDAR 发布频率：10~20Hz
- Odom 发布频率：30~50Hz
- IMU 发布频率：50~100Hz
- 控制频率：20~50Hz
- 端到端控制延迟目标：**<100ms**

### 说明
- 本期目标为“导航仿真实时性”，非严格硬实时
- 不强制要求 RT kernel

---

## 14.2 稳定性要求
- 单次运行连续 2 小时无崩溃
- 核心 topic 不应出现长时间中断
- `/clock` 不应无故停止推进
- 算法容器异常退出不应导致 sim-core 崩溃

---

## 14.3 可部署性要求
- 三个容器分别独立构建
- 支持 Docker Compose 启动
- 支持单机部署
- 优先支持 `network_mode: host` 的单机稳定运行方式

---

## 14.4 可维护性要求
- 日志分容器输出
- 参数文件分层管理
- 支持版本号标记
- 支持 topic 健康检查

---

## 14.5 可扩展性要求
- 后续可增加：
  - camera
  - pointcloud
  - 非 ROS 网关
  - 多实例
  - 真机 adapter
  - ROS1 兼容层

---

# 15. 多实例预留设计

虽然本期不要求必须实现多实例，但架构必须预留。

## 15.1 设计要求
- 每个实例独立 namespace
- 每个实例可独立 world / robot / params
- 每个实例可独立录包
- 必要时支持独立 ROS Domain ID

## 15.2 推荐规则
- `/sim01/scan`
- `/sim01/odom`
- `/sim01/cmd_vel`

后续如需要完全隔离，可增加：
- sim01 → Domain 10
- sim02 → Domain 11

---

# 16. 日志、监控与录包需求

---

## 16.1 日志
- 每个容器独立日志
- 启动参数打印清晰
- 错误日志可定位到节点级

## 16.2 健康检查
至少支持：
- `/clock` 是否增长
- `/scan` 是否有数据
- `/odom` 是否有数据
- `/tf` 是否连通
- `/cmd_vel` 是否被接收

## 16.3 录包
使用 `rosbag2 + MCAP` 作为默认方案。

### 默认录制 topic
- `/clock`
- `/scan`
- `/odom`
- `/imu/data`
- `/joint_states`
- `/tf`
- `/tf_static`
- `/cmd_vel`

---

# 17. 部署要求

---

## 17.1 部署方式
- 使用 Docker Compose 进行统一启动
- 三容器独立镜像管理：
  - `sim-core`
  - `adapter-gateway`
  - `algo-stack`

## 17.2 网络模式
### 本期建议
- 单机部署优先使用 `host network`

### 原因
- ROS2 DDS 发现更稳定
- 减少 bridge 网络下的 multicast/发现问题
- 降低联调成本

## 17.3 启动顺序
1. sim-core
2. adapter-gateway
3. algo-stack

## 17.4 启动门槛
algo-stack 启动前，必须满足：
- `/clock` 正常
- `/scan` 正常
- `/odom` 正常
- `/tf` 树完整

---

# 18. 验收标准

---

## 18.1 架构验收
- 三容器职责清晰
- 算法容器不直接依赖 Gazebo 原始 topic
- adapter 层完成标准接口统一

## 18.2 功能验收
- 启动仿真后，algo-stack 可正常订阅传感器数据
- algo-stack 输出 `/cmd_vel` 后，机器人在仿真中可运动
- `odom`、`scan`、`tf`、`clock` 正常联动
- 可以执行基础导航闭环验证

## 18.3 运维验收
- 可独立启动/停止任一容器
- 可录包与回放
- 可定位链路故障位置

## 18.4 性能验收
- 20~50Hz 控制闭环下系统运行稳定
- 端到端控制延迟满足 <100ms 目标
- 连续运行 2 小时无严重异常

---

# 19. 风险与规避

---

## 风险1：adapter 层边界失控
### 表现
- 把算法逻辑混入 adapter
- 把接口修补做成业务逻辑

### 规避
- 明确 adapter 只负责标准化，不负责智能决策

---

## 风险2：算法容器直接依赖仿真器细节
### 表现
- Nav2 直接订阅 Gazebo 原始 topic
- 算法参数与仿真 world 强绑定

### 规避
- 强制所有算法只认标准 topic 和 TF

---

## 风险3：TF 与时间基准混乱
### 表现
- frame 命名不一致
- 部分节点未开启 `use_sim_time`

### 规避
- 统一 TF 规范
- 将 `/clock`、frame 命名写入硬性规范

---

## 风险4：跨容器通信问题
### 表现
- ROS2 发现失败
- topic 丢失
- QoS 不匹配

### 规避
- 本期优先 host network
- QoS 显式配置
- 健康检查自动验证

---

## 风险5：镜像职责过重
### 表现
- algo 镜像包含 adapter 全逻辑
- sim 镜像包含大量调试工具

### 规避
- 严格按容器职责划分
- 调试工具不进入核心镜像

---

# 20. 研发实施建议

---

## Phase 1：基础联通
目标：
- sim-core + adapter-gateway + algo-stack 三容器跑通
- 基础 topic 联通
- `/cmd_vel` 驱动仿真机器人运动

交付：
- 最小 world
- 差速机器人
- `/scan /odom /imu /tf /clock /cmd_vel`

---

## Phase 2：导航闭环
目标：
- Nav2 跑通
- 可完成简单目标点导航

交付：
- map / localization / planner / controller
- 参数文件初版
- rosbag2 录包

---

## Phase 3：稳定性与可运维
目标：
- 健康检查
- 日志治理
- 回放复现
- 参数治理

交付：
- 健康检查节点
- Compose 启动模板
- 验收脚本

---

## Phase 4：扩展预留
目标：
- 为多实例、真机 adapter、跨网络网关预留结构

交付：
- namespace 规范
- 配置模板化
- 网关扩展点

---

# 21. 成功标准

本项目完成后，应满足以下“最终成功标准”：

1. **三层边界稳定**
   - 仿真、适配、算法职责明确，不相互污染

2. **算法可复用**
   - 同一 algo-stack 可复用到不同 world，后续可迁移到真机 adapter

3. **部署可控**
   - 三容器可独立构建、独立升级、独立排障

4. **仿真闭环有效**
   - 传感器 → 算法 → 控制 → 仿真反馈闭环稳定运行

5. **具备工程演进能力**
   - 不因本期方案阻断后续 ROS1、真机、非 ROS、跨网扩展

---

# 22. 附录：硬性架构红线

以下内容建议作为项目开发红线执行：

## 红线1
**sim-core 禁止承载任何导航算法。**

## 红线2
**algo-stack 禁止直接订阅 Gazebo/gz 原生 topic。**

## 红线3
**所有标准 topic、TF、clock、QoS 规则由 adapter-gateway 统一维护。**

## 红线4
**本期不引入 ROS1。**

## 红线5
**调试工具、可视化工具不进入核心生产镜像。**

## 红线6
**任何未来真机接入，也必须优先复用 adapter-gateway 的标准接口模型。**

---
