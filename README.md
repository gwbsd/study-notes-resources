# study-notes-resources
学习笔记和资料整理

## 论文笔记

- [论文笔记索引](papers/)
- [具身智能](papers/embodied-intelligence/)
- [无人机](papers/uav/)

## 同步脚本

`scripts/export_paper_notes.py` 可以把本地 `论文笔记.xlsx` 导出为 Markdown 笔记。

一键导出并推送到 GitHub：

```powershell
.\scripts\sync_paper_notes.ps1
```

默认读取桌面的 `论文笔记.xlsx`。如果文件在其他位置：

```powershell
.\scripts\sync_paper_notes.ps1 -WorkbookPath "C:\path\to\论文笔记.xlsx"
```
