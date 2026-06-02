# 实验10 - Access VPN 基本配置应用

## 网络拓扑

```
[PC1-Home] --- [Router-Guest-Net] --- [Central-Switch] --- [Router-Campus] --- [WEB Server: 192.168.0.253]
                                                    |                              |
                                              [Radius Server]              [FTP Server: 192.168.0.165]
```

## 设备说明

| 设备 | 名称 | 用途 |
|------|------|------|
| Router | Router-Campus | VPN服务器（总部路由器） |
| Router | Router-Guest-Net | 访客网络路由器 |
| Switch | Central-Switch | 中心交换机 |
| Server | Radius Server | AAA认证服务器 |
| PC | PC1-Home | VPN客户端 |
| Server | WEB Server | Web服务器 (192.168.0.253) |
| Server | FTP Server | FTP服务器 (192.168.0.165) |

---

## 配置步骤

### 步骤1: Router-Campus (VPN服务器) 基础配置

```cisco
! 进入特权模式
enable
configure terminal

! 设置主机名
hostname Router-Campus

! 配置接口IP地址 (根据实际拓扑调整)
interface GigabitEthernet0/0
 ip address 192.168.0.1 255.255.255.0
 no shutdown
 exit

interface GigabitEthernet0/1
 ip address 10.0.0.1 255.255.255.0
 no shutdown
 exit

! 配置路由 (根据实际网络调整)
ip route 0.0.0.0 0.0.0.0 10.0.0.2
```

### 步骤2: 配置VPN本地用户数据库和AAA

```cisco
! 配置AAA
aaa new-model

! 配置本地用户名和密码 (用于VPN认证)
username cisco password 0 cisco123

! 配置AAA认证
aaa authentication login default local
aaa authentication ppp default local
aaa authorization network default local

! 配置VPN地址池
ip local pool VPN-POOL 172.16.0.1 172.16.0.254
```

### 步骤3: 配置VPDN (PPTP VPN)

```cisco
! 启用VPDN
vpdn enable

! 配置VPDN组
vpdn-group 1
 ! 接受PPTP拨入请求
 accept-dialin
  protocol pptp
  virtual-template 1
 exit
```

### 步骤4: 配置虚拟模板接口

```cisco
! 配置虚拟模板接口
interface Virtual-Template1
 ip unnumbered GigabitEthernet0/0
 peer default ip address pool VPN-POOL
 ppp encrypt mppe auto
 ppp authentication ms-chap-v2
 no shutdown
 exit
```

### 步骤5: 配置PPTP VPN组（带密钥）

```cisco
! 配置VPN组和密钥
crypto isakmp policy 1
 encryption aes 256
 hash sha
 authentication pre-share
 group 2
 lifetime 86400
 exit

! 配置预共享密钥
crypto isakmp key cisco123 address 0.0.0.0 0.0.0.0
```

### 步骤6: 配置Radius服务器认证（可选）

```cisco
! 如果使用Radius服务器进行AAA认证
aaa authentication login VPN-AUTH group radius local
aaa authorization network VPN-AUTH group radius local

! 配置Radius服务器
radius-server host 192.168.0.10 key radius123

! 在VPDN组中使用Radius认证
vpdn-group 1
 accept-dialin
  protocol pptp
  virtual-template 1
 exit
```

---

## Router-Guest-Net 配置

```cisco
enable
configure terminal

hostname Router-Guest-Net

! 配置接口
interface GigabitEthernet0/0
 ip address 172.16.0.1 255.255.255.0
 no shutdown
 exit

interface GigabitEthernet0/1
 ip address 10.0.0.2 255.255.255.0
 no shutdown
 exit

! 配置默认路由
ip route 0.0.0.0 0.0.0.0 10.0.0.1
```

---

## PC1-Home (VPN客户端) 配置

在Packet Tracer中配置PC的VPN连接：

1. 打开PC1-Home的Desktop选项卡
2. 点击 **VPN** 图标
3. 配置以下参数：
   - **连接名称**: AccessVPN
   - **VPN服务器IP**: 10.0.0.1 (Router-Campus的外网接口IP)
   - **用户名**: cisco
   - **密码**: cisco123
   - **VPN类型**: PPTP
4. 点击 **Connect** 连接

---

## 测试验证

### 测试1: VPN连接测试
1. 在PC1-Home上建立VPN连接
2. 验证获取到VPN地址池中的IP地址 (172.16.0.x)

### 测试2: Ping测试
```bash
# 在PC1-Home上ping WEB服务器
ping 192.168.0.253

# ping FTP服务器
ping 192.168.0.165
```

### 测试3: Web访问测试
1. 在PC1-Home上打开Web Browser
2. 访问 http://192.168.0.253
3. 验证能够访问WEB服务器

### 测试4: FTP文件传输测试
1. 在PC1-Home上打开FTP客户端
2. 连接到 192.168.0.165
3. 上传 do-it.txt 文件
4. 验证文件传输成功

### 测试5: 模拟模式观察
1. 切换到 **Simulation** 模式
2. 发送数据包
3. 观察PPTP封装过程和VPN隧道建立

---

## Packet Tracer 操作步骤

### 1. 创建拓扑
1. 打开 Packet Tracer 7.3
2. 添加以下设备：
   - 2个 2911 路由器 (Router-Campus, Router-Guest-Net)
   - 1个 2960 交换机 (Central-Switch)
   - 3个 Server (WEB, FTP, Radius)
   - 1个 PC (PC1-Home)
3. 按照拓扑图连接设备

### 2. 配置IP地址
- 按照上述配置命令设置各设备IP地址
- 确保服务器IP正确：WEB=192.168.0.253, FTP=192.168.0.165

### 3. 配置VPN
- 在Router-Campus上执行VPN配置命令
- 配置VPDN组和虚拟模板

### 4. 配置AAA/Radius
- 如使用Radius服务器，配置Radius服务
- 在路由器上配置AAA指向Radius

### 5. 测试验证
- 从PC1-Home建立VPN连接
- 执行各项测试

---

## 注意事项

1. 确保所有接口都已启用 (no shutdown)
2. VPN地址池不要与现有网络冲突
3. Radius服务器密钥要与路由器配置一致
4. PPTP VPN需要配置MPPE加密
5. 保存配置：`write memory`
