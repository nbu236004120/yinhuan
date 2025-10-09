import torch
print(torch.__version__)
print(torch.version.cuda)     # PyTorch 自带的 CUDA 版本（如果有的话）
print(torch.cuda.is_available())
print(torch.cuda.device_count())
if torch.cuda.is_available():
    print(torch.cuda.get_device_name(0))