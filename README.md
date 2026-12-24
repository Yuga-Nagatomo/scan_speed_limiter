# scan_speed_limiter

ROS 2のLiDAR（LaserScan）を利用して、ロボット前方の障害物との距離に応じて前進速度を自動的に制限するパッケージです。

障害物が近づくと前進速度を段階的に下げ、一定距離以内になると前進を停止します。また、LiDARのデータが一定時間届かない場合も、安全のため前進を停止します。

## 概要

- ROS 2を使用した速度制限ノード
- ロボット正面から左右30度の範囲にある障害物を検出
- 障害物との距離に応じて前進速度を調整
- 障害物が近い場合は前進速度を0にする
- LiDARデータが古くなった場合も前進速度を0にする
- 旋回速度など、前進速度以外の指令は維持する

## 動作環境

- ROS 2 Jazzy
- Python 3
- Ubuntu 24.04を想定

## 依存パッケージ

- rclpy
- sensor_msgs
- geometry_msgs

## インストール方法

ROS 2 Jazzyの環境を用意したうえで、ワークスペースにリポジトリをクローンします。

```bash
cd ~/ros2_ws/src
git clone https://github.com/Yuga-Nagatomo/scan_speed_limiter.git
```

ワークスペースのルートに戻り、ビルドします。

```bash
cd ~/ros2_ws
colcon build --packages-select scan_speed_limiter
source install/setup.bash
```

## 実行方法

以下のコマンドでノードを起動します。

```bash
ros2 run scan_speed_limiter scan_speed_limiter_node
```

## ROS 2トピック

| トピック名 | メッセージ型 | 内容 |
|---|---|---|
| `/scan` | `sensor_msgs/msg/LaserScan` | LiDARの距離情報を受信 |
| `/cmd_vel_raw` | `geometry_msgs/msg/Twist` | 制限前の速度指令を受信 |
| `/cmd_vel_safe` | `geometry_msgs/msg/Twist` | 制限後の速度指令を出力 |

## パラメータ

| パラメータ名 | 初期値 | 内容 |
|---|---:|---|
| `slow_down_distance` | 1.0 | この距離より近いと減速を開始（m） |
| `stop_distance` | 0.3 | この距離以下で前進を停止（m） |
| `scan_timeout` | 0.5 | LiDARデータの受信が途絶えたと判断する時間（秒） |

## 速度制限の仕組み

障害物との距離に応じて、前進速度に倍率を掛けます。

- 1.0m以上：元の前進速度を維持
- 0.3m以下：前進速度を0にする
- 0.3mから1.0mの間：距離に応じて線形に減速

ロボット正面の左右30度の範囲を対象とし、有効な距離データのうち最も近い値を使用します。

## テスト

以下のコマンドでテストを実行できます。

```bash
cd ~/ros2_ws
colcon test --packages-select scan_speed_limiter
colcon test-result --verbose
```

速度計算の単体テストに加えて、ROS 2トピックを使用した通信テストを実装しています。

## ライセンス

BSD-3-Clause License

## 注意事項

このパッケージは障害物との距離に応じて速度を制限する補助機能です。実際のロボットの衝突防止や安全を保証するものではありません。実機で使用する場合は、十分な安全確認と別途の安全機構を用意してください。
