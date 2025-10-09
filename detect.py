from sympy.plotting import plot3d_parametric_surface

from ultralytics import YOLO

if __name__ == '__main__':

    # Load a model
    model = YOLO(model=r'C:\Users\28236\Desktop\yinhuanshibie\yihuanshibie\runs\obb\train2\weights\best.pt')
    results=model.predict(
        source=r'C:\Users\28236\Desktop\yinhuanshibie\yihuanshibie\datasets\testset\images',
        save=True,
        show=False,
        iou=0.1,  # 降低IoU阈值，默认通常为0.7
        conf=0.4,  # 提高置信度阈值过滤低质量框
        )
