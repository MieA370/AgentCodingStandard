# ACS Project Marker / ACS 项目标记

This file marks the project as using ACS. Fill it in for the receiving project when following the [deployment guide](standards/DEPLOYMENT.md).

本文件标记项目采用了 ACS。按[部署说明](standards/DEPLOYMENT-CN.md)接入时，将下列值换成接入项目自己的配置。

| Field / 字段 | Value / 当前值 |
| --- | --- |
| ACS source / 规范来源 | This repository / 本仓库 |
| Adopted revision / 采用版本 | Current Git checkout / 当前检出的 Git 版本 |
| Disk quota limit / 磁盘配额上限 | Unset / 未设置 |
| Directory tree to measure / 统计目录树 | Unset / 未设置 |
| Counted and excluded files / 计入与排除的文件范围 | Unset / 未设置 |
| Measurement record / 测量记录位置 | Current task result / 本次任务结果 |

For a project with a quota, give its limit in bytes or with an explicit unit. Record the actual directory tree and which files count toward the quota. Follow the [project work rules](AGENTS.md) for task measurements.

为项目设置配额时，用字节或明确的容量单位填写上限，写明实际统计的目录树及计入和排除的范围。任务开始前与完成前的测量按[项目工作规范](standards/AGENTS-CN.md#磁盘配额)执行。
