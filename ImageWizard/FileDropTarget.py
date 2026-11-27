import wx
import os
from PIL import Image


class FileDropTarget(wx.FileDropTarget):
    def __init__(self, listbox, dir_picker=None):
        super().__init__()
        self.listbox = listbox
        self.dir_picker = dir_picker

    def OnDropFiles(self, x, y, filenames):
        for file in filenames:
            self.listbox.Append(file)

        if filenames and self.dir_picker:
            first_file_path = filenames[0]
            dir_path = os.path.dirname(first_file_path)
            self.dir_picker.SetPath(dir_path)

        return True


class TextureListCtrlFileDropTarget(wx.FileDropTarget):
    """支持“拖拽图片文件到 wx.ListCtrl”的拖放目标。

    拖入后逐个用 Pillow 读取图片尺寸，可读取的文件在列表末尾追加一行：
      第0列 = 完整路径名
      第1列 = 原宽度
      第2列 = 原高度
      第3列 = 新宽度（初始等于原宽度）
      第4列 = 新高度（初始等于原高度）
    Pillow 无法识别或读取失败的文件直接跳过。
    """

    def __init__(self, list_ctrl):
        super().__init__()
        self.list_ctrl = list_ctrl

    def OnDropFiles(self, x, y, filenames):
        for file_path in filenames:
            # 只处理真实存在的文件，目录等直接跳过
            if not os.path.isfile(file_path):
                continue

            try:
                # 只读取图片尺寸，不真正解码像素数据；Pillow 不支持的格式会抛异常
                with Image.open(file_path) as img:
                    width, height = img.size
            except Exception:
                # 读不出来的图片跳过不处理
                continue

            full_path = os.path.abspath(file_path)  # 完整路径名
            row = self.list_ctrl.InsertItem(self.list_ctrl.GetItemCount(), full_path)
            self.list_ctrl.SetItem(row, 1, str(width))   # 原宽度
            self.list_ctrl.SetItem(row, 2, str(height))  # 原高度
            self.list_ctrl.SetItem(row, 3, str(width))   # 新宽度，先对应原宽度
            self.list_ctrl.SetItem(row, 4, str(height))  # 新高度，先对应原高度
            self.list_ctrl.SetItem(row, 5, "LANCZOS")    # 重采样方式默认 LANCZOS

        return True
