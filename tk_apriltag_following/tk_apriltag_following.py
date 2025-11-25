#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from tf2_ros import TransformException
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener
from geometry_msgs.msg import TwistStamped
import math


class TkApriltagFollowing(Node):
    def __init__(self):
        super().__init__('tk_apriltag_following')
        
        # 创建 TF2 buffer 和 listener
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        # 声明参数
        self.declare_parameter('source_frame', 'camera_link')
        self.declare_parameter('target_frame', 'object')
        self.declare_parameter('cmd_vel_topic', 'cmd_vel')
        self.declare_parameter('target_distance', 0.5)
        self.declare_parameter('linear_gain', 0.5)
        self.declare_parameter('angular_gain', 1.0)
        self.declare_parameter('max_linear_speed', 0.3)
        self.declare_parameter('max_angular_speed', 0.5)
        self.declare_parameter('min_distance', 0.3)
        self.declare_parameter('update_rate', 10.0)
        self.declare_parameter('tf_timeout', 0.1)
        
        # 获取坐标系参数
        self.source_frame = self.get_parameter('source_frame').value
        self.target_frame = self.get_parameter('target_frame').value
        cmd_vel_topic = self.get_parameter('cmd_vel_topic').value
        
        # 创建速度发布器
        self.cmd_vel_pub = self.create_publisher(TwistStamped, cmd_vel_topic, 10)
        
        # 创建定时器
        update_rate = self.get_parameter('update_rate').value
        self.timer = self.create_timer(1.0 / update_rate, self.timer_callback)
        
        # 记录上次成功获取 TF 的时间
        self.last_tf_time = None
        
        self.get_logger().info('TK AprilTag Following Node Started')
        self.get_logger().info(f'Listening for transform: {self.source_frame} -> {self.target_frame}')
        self.get_logger().info(f'Publishing velocity commands to /{cmd_vel_topic}')
    
    def timer_callback(self):
        try:
            # 查询从 camera_link 到 object 的变换
            transform = self.tf_buffer.lookup_transform(
                self.source_frame,
                self.target_frame,
                rclpy.time.Time())
            
            # 检查 TF 是否有更新
            current_tf_time = transform.header.stamp
            tf_timeout = self.get_parameter('tf_timeout').value
            
            # 如果是第一次获取或 TF 有更新
            if self.last_tf_time is None or current_tf_time != self.last_tf_time:
                self.last_tf_time = current_tf_time
            else:
                # TF 未更新，检查超时
                elapsed = self.get_clock().now() - rclpy.time.Time.from_msg(current_tf_time)
                if elapsed.nanoseconds / 1e9 > tf_timeout:
                    self.get_logger().warn('TF not updated! Stopping robot.')
                    cmd = TwistStamped()
                    cmd.header.stamp = self.get_clock().now().to_msg()
                    cmd.header.frame_id = self.source_frame
                    cmd.twist.linear.x = -0.1
                    self.cmd_vel_pub.publish(cmd)
                    return
            
            # 提取位置和姿态信息
            trans = transform.transform.translation
            
            # 计算距离和角度
            # 假设相机朝向是 +X 方向，左右是 Y 方向
            distance = math.sqrt(trans.x**2 + trans.y**2 + trans.z**2)
            lateral_offset = trans.y  # 左右偏移
            forward_distance = trans.x  # 前向距离
            
            # 获取参数
            target_distance = self.get_parameter('target_distance').value
            linear_gain = self.get_parameter('linear_gain').value
            angular_gain = self.get_parameter('angular_gain').value
            max_linear_speed = self.get_parameter('max_linear_speed').value
            max_angular_speed = self.get_parameter('max_angular_speed').value
            min_distance = self.get_parameter('min_distance').value
            
            # 创建速度消息
            cmd = TwistStamped()
            cmd.header.stamp = self.get_clock().now().to_msg()
            cmd.header.frame_id = self.source_frame
            
            # 计算线速度（基于前向距离误差）
            distance_error = forward_distance - target_distance
            if forward_distance > min_distance:
                cmd.twist.linear.x = linear_gain * distance_error
                # 限制最大速度
                cmd.twist.linear.x = max(-max_linear_speed, min(max_linear_speed, cmd.twist.linear.x))
            else:
                cmd.twist.linear.x = -0.1
                self.get_logger().warn('Too close to target! Stopping.')
            
            # 计算角速度（基于左右偏移）
            angle_error = math.atan2(lateral_offset, forward_distance)
            cmd.twist.angular.z = angular_gain * angle_error
            # 限制最大角速度
            cmd.twist.angular.z = max(-max_angular_speed, min(max_angular_speed, cmd.twist.angular.z))
            
            # 发布速度命令
            self.cmd_vel_pub.publish(cmd)
            
            # 打印调试信息
            self.get_logger().info(
                f'\n=== AprilTag Following ===\n'
                f'Distance: {distance:.3f}m | Forward: {forward_distance:.3f}m | Lateral: {lateral_offset:.3f}m\n'
                f'Linear vel: {cmd.twist.linear.x:.3f} m/s | Angular vel: {cmd.twist.angular.z:.3f} rad/s\n'
                f'=========================='
            )
            
        except TransformException as ex:
            # 如果查询失败（例如还没有检测到标签），停止机器人
            cmd = TwistStamped()
            cmd.header.stamp = self.get_clock().now().to_msg()
            cmd.header.frame_id = self.source_frame
            cmd.twist.linear.x = -0.1
            self.cmd_vel_pub.publish(cmd)
            self.get_logger().debug(
                f'Could not transform {self.source_frame} to {self.target_frame}: {ex}')


def main(args=None):
    rclpy.init(args=args)
    node = TkApriltagFollowing()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
