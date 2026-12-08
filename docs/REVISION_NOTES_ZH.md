# 第二版主线整理说明

本版目录为 `AI-improved-Code_for_github_1`，上一版 `AI-improved-Code_for_github` 保留不动。此轮按各阶段的输入和最终输出裁剪代码，不再把历史探索、绘图和不同样本版本一起作为发布入口。

## 按你的六项要求处理

1. 发布代码中的项目名统一为 **VISMORE / vismore**。共享去重模块改为 `remove_duplicate_vismore_reads.py`，调用方同步更新；历史文件名只保留在来源审计记录中。
2. 各 notebook 只保留主线计算、必要导出和少量 QC。2D RNA assignment 改名为 `assign_rna_to_cells.ipynb`，保留单核筛选、RNA 到 mask 的分配及表达矩阵输出，删除依赖 annotation 的空间投影等支线。解码、Cellpose、cell annotation、niche 同样删去互相替代或只用于制图的分支。
3. 组织术语统一为 **2D section、3D slice**。数组切片的技术术语、Python API、既有 CSV 字段和稳定 cell ID 不做会破坏兼容性的机械替换。
4. Vessel extraction 只保留 **No19 参数的一份 batch**。入口为 `3D/4_vessel_extraction/01_extract_vessels_batch.ipynb`，保留从 DAPI 到 vessel masks、graphs 和坐标导出的链条。
5. 3D 文件夹按 **1_image_preprocess → 2_signal_extraction_and_decoding → 3_segmentation → 4_vessel_extraction → 5_rna_assignment → 6_cell_annotation → 7_niche** 编号。第 3、4 步在得到图像后可并行进行。
6. **不附 Data，也不附示例数据。** 文档改为最终处理数据通过 Zenodo 提供。尚未收到正式 URL/DOI，因此没有编造链接；最终数据也不被描述成包含全部原始图像和中间结果。

每个阶段目录下都有 README，列出 notebook/脚本的输入、输出和执行顺序。全局入口见 [INPUT_OUTPUT.md](INPUT_OUTPUT.md)。

## 需要核验的实质修改

| 修改 | 原因和影响 |
| --- | --- |
| 2D cytoplasm 准备改为明确的 CYX 双通道切块 | 旧 2D 目录中的准备 notebook 实际混有 ZYX 和 vessel 内容。本版组合原有 2D RNA merge/DAPI stack 与原 800/200 tile/overlap 规则，新增 CYX 切块接口；已用临时数组验证坐标、轴顺序和覆盖，未运行真实模型推理。 |
| 阶段路径和导出名称统一 | 2D 使用 `results/2D/<RUN_ID>`；3D 图像到分配阶段使用 `results/3D/<SLICE_ID>`，注释和 niche 使用各自公共工作目录。生产者与消费者同步改名，删除旧缓存读回和手动搬文件的部分假设。 |
| 3D 图像主线衔接 | 分离 Z 校正和 XY resampling 的中间目录，使 Z 校正实际进入后续处理；两级注册从原来选择的 2 路扩展到全部 7 路 moving channels；B-spline 从 tile 0 运行并统一变换保存/传播路径。原有通道重建代码由 segmentation 移到 preprocessing。原数值运算保留，但执行范围和文件衔接发生变化，应对真实输入核验。 |
| 3D segmentation 的输入对齐 | 移除遗留样本编号，并对齐 cytoplasm/DAPI、cut-info 和全局 mask 的读写位置。 |
| Annotation 导出补全 | broad AnnData 在 HDBSCAN 完成后保存，明确导出后续需要的 cell-index tables；后续 AnnData 文件名与合并入口一致。孤立的 Step2-C 重聚类移除，没有冒充缺失的 Step2A。 |
| Niche 缓存与 module 合并 | 每阶段使用明确的邻居矩阵和输出目录，移除历史 42/57/71/86 px 缓存名混读；只读取本轮实际生成的 slice 文件。组合前检查 module 文件和 cell ID，一份 Module 15 注释不会被静默用于其他 modules。 |
| Cellpose 版本检查 | 2D/3D 分割在实例化 cyto3 前显式要求 Cellpose 3，遇到 v4 会报明确信息，不会静默使用 cpsam；没有替换模型权重。 |
| 兼容性和空输入边界 | pandas `DataFrame.append` 改为 `concat`；RNA assignment 的有效性数组显式设为布尔类型，避免空 RNA 表丢失列后报错。正常非空分配规则保留。 |

各文件的具体修改、选取/移除的 cells 和检查结果见 [来源总表](SOURCE_MANIFEST.csv) 及 `docs/audit/` 中的报告。所有演示检查只在临时目录运行，没有把测试数据放入本版。

本轮没有从本地历史库另加一套分析算法。上一版从 `Data_Processing_Code_3D/lib/` 补入的 8 个 Python wrappers，以及从 `260902_Niche_conclude.ipynb`、`3D-Data-Niche_Final_annotation_combine_0915.ipynb` 补入的 module 映射/合并部分，继续作为本版相应主线的来源。来源总表以未改动的上一版为基准，逐文件记录保留、重构或移除。

## 保留的科学参数与外部输入边界

- **2D 全图 mask 重建仍是外部边界。** 本版可生成 tile masks，但没有凭空补造全局 ID 拼接算法；RNA assignment 需要既有的全图 cell-label image。
- **2D 解码和预处理既有行为保留。** weighted-Hamming rescue 允许部分明确碱基差异；CIDRE 结果没有接入原 resize 分支；固定 28×22 网格仍需核验。extractor 原有边缘 tile 判断和小于 overlap 的图像行为也记入阶段报告，未在本次裁剪中更改 spot 保留规则。
- **Cellpose 历史模型仍需核对。** 当前本机 Cellpose 4.0.8 会忽略 `model_type`，源调用写着 cyto3 不足以证明原结果使用哪套权重。代码未改成新的分割方法，建议环境与实际环境快照均保留。
- **Step2A 是明确的外部 AnnData 输入。** 已有 Step2-C 只选择 glia，不能替代合并阶段要求的 Step2A。
- **Niche 的实际执行半径仍为 86/43 坐标单位。** 没有为迎合方法中的 60/40 µm 擅改数字；需结合数据坐标标定确认。Modules 1–14 的 curated maps 或最终 module tables 仍需来自实际分析，不能套用 Module 15 的映射。
- CCFv3 配准、切片整体重建及 atlas/vessel/细胞共用空间坐标仍以明确的外部变换/表格作为边界，没有以合并标签替代这些操作。

这份代码包通过静态检查及有限的独立函数检查，**没有执行完整实验数据流程，也未验证重新安装环境或真实 GPU 分割结果**。准确的检查范围见 [VALIDATION.json](VALIDATION.json)。
