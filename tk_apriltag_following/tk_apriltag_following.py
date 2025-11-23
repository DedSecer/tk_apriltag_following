#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from tf2_ros import TransformException
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener


class TkApriltagFollowing(Node):
    def __init__(self):
        super().__init__('tk_apriltag_following')
        
        # 创建 TF2 buffer 和 listener
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        # 定义坐标系
        self.source_frame = 'camera_link'
        self.target_frame = 'object'
        
        # 创建定时器，每秒查询一次变换
        self.timer = self.create_timer(0.1, self.timer_callback)
        
        self.get_logger().info(f'TK AprilTag Following Node Started')
        self.get_logger().info(f'Listening for transform: {self.source_frame} -> {self.target_frame}')
    
    def timer_callback(self):
        try:
            # 查询从 camera_link 到 object 的变换
            transform = self.tf_buffer.lookup_transform(
                self.source_frame,
                self.target_frame,
                rclpy.time.Time())
            
            # 提取位置和姿态信息
            trans = transform.transform.translation
            rot = transform.transform.rotation
            
            # 打印变换信息
            self.get_logger().info(
                f'\n=== Transform: {self.source_frame} -> {self.target_frame} ===\n'
                f'Position: x={trans.x:.4f}, y={trans.y:.4f}, z={trans.z:.4f}\n'
                f'Rotation: x={rot.x:.4f}, y={rot.y:.4f}, z={rot.z:.4f}, w={rot.w:.4f}\n'
                f'=========================================='
            )
            
        except TransformException as ex:
            # 如果查询失败（例如还没有检测到标签），输出调试信息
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
