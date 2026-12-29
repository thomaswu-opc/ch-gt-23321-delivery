# 制作来源与使用范围

| 内容 | 制作方式与来源 |
| --- | --- |
| 模型与分件 | 本单独立设计，用原生网格、曲线、修改器和层级搭建。逐件名称、所属集合、用材和修改器见 evidence/detail.json 的 parts。 |
| 材质与纹理 | 自制节点和程序参数，不依赖外部图片、下载纹理或付费素材。 |
| 控制与反馈 | 自定义属性、局部坐标及简单表达式驱动。控制项和改参数据见 task.json。 |
| 布光、视图 | 在本工程中设置相机和光源，直接由 Blender Cycles 渲染。图像压缩像素块保留原样，未附工作站文件路径。 |
| 验证和说明 | 为原生工程编写的验证脚本和操作说明。测量过程在 Blender 中实际运行，程序执行摘要和可复算记录随包附上。 |

使用生成式 AI 辅助原创构思、参数设定、程序化制作、检查脚本和说明撰写。未使用外购模型、商标、真人资料、真实业务数据或第三方贴图。Blender 软件本身不随包分发。

允许本单委托方将以上本项目原创交付物用于内部评测、分析、改编造题、改写加工，以及 AI 模型训练与评测。允许为上述目的复制、修改和复现。此声明不涉及第三方软件的权利转让。

## 索引

本版的原生自制节点材质共 20 种，分别为 BrightEdge、BrushedTube、ButtonOrange、CutTool、DeepRubber、EdgeRubber、GraphiteMetal、HubEnamel、Liner、MouldedRib、PetrolShell、SatinMetal、ShoulderGuard、Stitch、StudioGround、TapeThread、TireCompound、ToothAlloy、WarmMetal、WovenTape。

| 原创部件 | 所属集合 | 原生类型 | 用材 | 程序化构造 |
| --- | --- | --- | --- | --- |
| AxleCap_FL_A | Casters | MESH | SatinMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| AxleCap_FL_B | Casters | MESH | SatinMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| AxleCap_FR_A | Casters | MESH | SatinMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| AxleCap_FR_B | Casters | MESH | SatinMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| AxleCap_RL_A | Casters | MESH | SatinMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| AxleCap_RL_B | Casters | MESH | SatinMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| AxleCap_RR_A | Casters | MESH | SatinMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| AxleCap_RR_B | Casters | MESH | SatinMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| AxleWasher_FL_A | Casters | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| AxleWasher_FL_B | Casters | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| AxleWasher_FR_A | Casters | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| AxleWasher_FR_B | Casters | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| AxleWasher_RL_A | Casters | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| AxleWasher_RL_B | Casters | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| AxleWasher_RR_A | Casters | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| AxleWasher_RR_B | Casters | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| Axle_FL | Casters | MESH | BrightEdge | BEVEL / WEIGHTED_NORMAL |
| Axle_FR | Casters | MESH | BrightEdge | BEVEL / WEIGHTED_NORMAL |
| Axle_RL | Casters | MESH | BrightEdge | BEVEL / WEIGHTED_NORMAL |
| Axle_RR | Casters | MESH | BrightEdge | BEVEL / WEIGHTED_NORMAL |
| BandAnchor_L_0 | Handle | MESH | Liner | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BandAnchor_L_1 | Handle | MESH | Liner | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BandAnchor_R_0 | Handle | MESH | Liner | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BandAnchor_R_1 | Handle | MESH | Liner | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_FL_0 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_FL_1 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_FL_2 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_FL_3 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_FR_0 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_FR_1 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_FR_2 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_FR_3 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_RL_0 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_RL_1 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_RL_2 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_RL_3 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_RR_0 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_RR_1 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_RR_2 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseBolt_RR_3 | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseGasket_FL | Casters | MESH | DeepRubber | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseGasket_FR | Casters | MESH | DeepRubber | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseGasket_RL | Casters | MESH | DeepRubber | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| BaseGasket_RR | Casters | MESH | DeepRubber | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| Base_FL | Casters | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Base_FR | Casters | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Base_RL | Casters | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Base_RR | Casters | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Bearing_FL | Casters | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| Bearing_FR | Casters | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| Bearing_RL | Casters | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| Bearing_RR | Casters | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| ButtonSeat | Handle | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| CarryCap_L_0 | Closure | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| CarryCap_L_1 | Closure | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| CarryCap_R_0 | Closure | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| CarryCap_R_1 | Closure | MESH | WarmMetal | BEVEL / WEIGHTED_NORMAL |
| CarryCheek_L_0 | Closure | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| CarryCheek_L_1 | Closure | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| CarryCheek_R_0 | Closure | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| CarryCheek_R_1 | Closure | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| CarryGrip | Closure | MESH | DeepRubber | BOOLEAN / BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| CarryPin_L | Closure | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| CarryPin_R | Closure | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| CarrySeat_L | Closure | MESH | ShoulderGuard | BOOLEAN / BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| CarrySeat_R | Closure | MESH | ShoulderGuard | BOOLEAN / BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| CarrySupport_L_0 | Closure | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| CarrySupport_L_1 | Closure | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| CarrySupport_R_0 | Closure | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| CarrySupport_R_1 | Closure | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| CarryTexture | Closure | MESH | EdgeRubber | ARRAY / BEVEL / WEIGHTED_NORMAL |
| ChannelFoot_L | Handle | MESH | DeepRubber | BEVEL / WEIGHTED_NORMAL |
| ChannelFoot_R | Handle | MESH | DeepRubber | BEVEL / WEIGHTED_NORMAL |
| Channel_L | Shell | MESH | Liner | BEVEL / WEIGHTED_NORMAL |
| Channel_R | Shell | MESH | Liner | BEVEL / WEIGHTED_NORMAL |
| ForkTrim_FL_A | Casters | MESH | SatinMetal | 基础几何 |
| ForkTrim_FL_B | Casters | MESH | SatinMetal | 基础几何 |
| ForkTrim_FR_A | Casters | MESH | SatinMetal | 基础几何 |
| ForkTrim_FR_B | Casters | MESH | SatinMetal | 基础几何 |
| ForkTrim_RL_A | Casters | MESH | SatinMetal | 基础几何 |
| ForkTrim_RL_B | Casters | MESH | SatinMetal | 基础几何 |
| ForkTrim_RR_A | Casters | MESH | SatinMetal | 基础几何 |
| ForkTrim_RR_B | Casters | MESH | SatinMetal | 基础几何 |
| Fork_FL | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| Fork_FR | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| Fork_RL | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| Fork_RR | Casters | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| Front_Rib | Shell | MESH | MouldedRib | ARRAY / BEVEL / WEIGHTED_NORMAL |
| Front_Shell | Shell | MESH | PetrolShell | SOLIDIFY / BEVEL / WEIGHTED_NORMAL |
| Grip | Handle | MESH | DeepRubber | BOOLEAN / BOOLEAN / BOOLEAN / BOOLEAN / BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GripRivet_L | Handle | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| GripRivet_R | Handle | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| GripSocket_L | Handle | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| GripSocket_R | Handle | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| GripTrimPad_L | Handle | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GripTrimPad_R | Handle | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GripTrim_L | Handle | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| GripTrim_R | Handle | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| GuardPad_0_0 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GuardPad_0_1 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GuardPad_0_2 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GuardPad_0_3 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GuardPad_1_0 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GuardPad_1_1 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GuardPad_1_2 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GuardPad_1_3 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GuardStud_0_0 | Shell | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuardStud_0_1 | Shell | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuardStud_0_2 | Shell | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuardStud_0_3 | Shell | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuardStud_1_0 | Shell | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuardStud_1_1 | Shell | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuardStud_1_2 | Shell | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuardStud_1_3 | Shell | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| Guard_0_0 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Guard_0_1 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Guard_0_2 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Guard_0_3 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Guard_1_0 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Guard_1_1 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Guard_1_2 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Guard_1_3 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| GuideFix_L_0 | Handle | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuideFix_L_1 | Handle | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuideFix_R_0 | Handle | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuideFix_R_1 | Handle | MESH | GraphiteMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| GuideLip_L | Handle | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| GuideLip_R | Handle | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| Guide_L | Handle | MESH | ShoulderGuard | BOOLEAN / BOOLEAN / BOOLEAN / BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| Guide_R | Handle | MESH | ShoulderGuard | BOOLEAN / BOOLEAN / BOOLEAN / BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| HubLine_FL_A | Casters | MESH | GraphiteMetal | 基础几何 |
| HubLine_FL_B | Casters | MESH | GraphiteMetal | 基础几何 |
| HubLine_FR_A | Casters | MESH | GraphiteMetal | 基础几何 |
| HubLine_FR_B | Casters | MESH | GraphiteMetal | 基础几何 |
| HubLine_RL_A | Casters | MESH | GraphiteMetal | 基础几何 |
| HubLine_RL_B | Casters | MESH | GraphiteMetal | 基础几何 |
| HubLine_RR_A | Casters | MESH | GraphiteMetal | 基础几何 |
| HubLine_RR_B | Casters | MESH | GraphiteMetal | 基础几何 |
| HubStud_FL_A_0 | Casters | MESH | SatinMetal | ARRAY / BEVEL / WEIGHTED_NORMAL |
| HubStud_FL_B_0 | Casters | MESH | SatinMetal | ARRAY / BEVEL / WEIGHTED_NORMAL |
| HubStud_FR_A_0 | Casters | MESH | SatinMetal | ARRAY / BEVEL / WEIGHTED_NORMAL |
| HubStud_FR_B_0 | Casters | MESH | SatinMetal | ARRAY / BEVEL / WEIGHTED_NORMAL |
| HubStud_RL_A_0 | Casters | MESH | SatinMetal | ARRAY / BEVEL / WEIGHTED_NORMAL |
| HubStud_RL_B_0 | Casters | MESH | SatinMetal | ARRAY / BEVEL / WEIGHTED_NORMAL |
| HubStud_RR_A_0 | Casters | MESH | SatinMetal | ARRAY / BEVEL / WEIGHTED_NORMAL |
| HubStud_RR_B_0 | Casters | MESH | SatinMetal | ARRAY / BEVEL / WEIGHTED_NORMAL |
| Hub_FL_A | Casters | MESH | HubEnamel | BEVEL / WEIGHTED_NORMAL |
| Hub_FL_B | Casters | MESH | HubEnamel | BEVEL / WEIGHTED_NORMAL |
| Hub_FR_A | Casters | MESH | HubEnamel | BEVEL / WEIGHTED_NORMAL |
| Hub_FR_B | Casters | MESH | HubEnamel | BEVEL / WEIGHTED_NORMAL |
| Hub_RL_A | Casters | MESH | HubEnamel | BEVEL / WEIGHTED_NORMAL |
| Hub_RL_B | Casters | MESH | HubEnamel | BEVEL / WEIGHTED_NORMAL |
| Hub_RR_A | Casters | MESH | HubEnamel | BEVEL / WEIGHTED_NORMAL |
| Hub_RR_B | Casters | MESH | HubEnamel | BEVEL / WEIGHTED_NORMAL |
| Inner_L | Handle | MESH | BrushedTube | SOLIDIFY / BEVEL / WEIGHTED_NORMAL |
| Inner_R | Handle | MESH | BrushedTube | SOLIDIFY / BEVEL / WEIGHTED_NORMAL |
| Kingpin_FL | Casters | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| Kingpin_FR | Casters | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| Kingpin_RL | Casters | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| Kingpin_RR | Casters | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| PullAccent_Lower | Closure | MESH | ButtonOrange | BEVEL / WEIGHTED_NORMAL |
| PullAccent_Upper | Closure | MESH | ButtonOrange | BEVEL / WEIGHTED_NORMAL |
| PullEar_Lower_0 | Closure | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| PullEar_Lower_1 | Closure | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| PullEar_Upper_0 | Closure | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| PullEar_Upper_1 | Closure | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| PullPin_Lower | Closure | MESH | BrightEdge | BEVEL / WEIGHTED_NORMAL |
| PullPin_Upper | Closure | MESH | BrightEdge | BEVEL / WEIGHTED_NORMAL |
| PullReturn_Lower | Closure | MESH | ButtonOrange | BEVEL / WEIGHTED_NORMAL |
| PullReturn_Upper | Closure | MESH | ButtonOrange | BEVEL / WEIGHTED_NORMAL |
| Pull_Lower | Closure | MESH | SatinMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| Pull_Upper | Closure | MESH | SatinMetal | BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| RearRailInset_L | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| RearRailInset_R | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| RearRail_L | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| RearRail_R | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Rear_Shell | Shell | MESH | PetrolShell | SOLIDIFY / BOOLEAN / BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| Release_Button | Handle | MESH | ButtonOrange | BOOLEAN / BOOLEAN / BOOLEAN / BEVEL / WEIGHTED_NORMAL |
| RestFoot_0_0 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| RestFoot_0_1 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| RestFoot_1_0 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| RestFoot_1_1 | Shell | MESH | EdgeRubber | BEVEL / WEIGHTED_NORMAL |
| RestGrip_0_0 | Shell | MESH | DeepRubber | ARRAY / BEVEL / WEIGHTED_NORMAL |
| RestGrip_0_1 | Shell | MESH | DeepRubber | ARRAY / BEVEL / WEIGHTED_NORMAL |
| RestGrip_1_0 | Shell | MESH | DeepRubber | ARRAY / BEVEL / WEIGHTED_NORMAL |
| RestGrip_1_1 | Shell | MESH | DeepRubber | ARRAY / BEVEL / WEIGHTED_NORMAL |
| RestPad_0_0 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| RestPad_0_1 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| RestPad_1_0 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| RestPad_1_1 | Shell | MESH | ShoulderGuard | BEVEL / WEIGHTED_NORMAL |
| Rim_FL_A | Casters | MESH | SatinMetal | 基础几何 |
| Rim_FL_B | Casters | MESH | SatinMetal | 基础几何 |
| Rim_FR_A | Casters | MESH | SatinMetal | 基础几何 |
| Rim_FR_B | Casters | MESH | SatinMetal | 基础几何 |
| Rim_RL_A | Casters | MESH | SatinMetal | 基础几何 |
| Rim_RL_B | Casters | MESH | SatinMetal | 基础几何 |
| Rim_RR_A | Casters | MESH | SatinMetal | 基础几何 |
| Rim_RR_B | Casters | MESH | SatinMetal | 基础几何 |
| SleeveBand_L_0 | Handle | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| SleeveBand_L_1 | Handle | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| SleeveBand_R_0 | Handle | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| SleeveBand_R_1 | Handle | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| Sleeve_L | Handle | MESH | GraphiteMetal | SOLIDIFY / BEVEL / WEIGHTED_NORMAL |
| Sleeve_R | Handle | MESH | GraphiteMetal | SOLIDIFY / BEVEL / WEIGHTED_NORMAL |
| SliderBase_Lower | Closure | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| SliderBase_Upper | Closure | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| SliderInlay_Lower | Closure | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| SliderInlay_Upper | Closure | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| Slider_Lower | Closure | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| Slider_Upper | Closure | MESH | SatinMetal | BEVEL / WEIGHTED_NORMAL |
| StitchJoin_Front | Closure | MESH | Stitch | 基础几何 |
| StitchJoin_Rear | Closure | MESH | Stitch | 基础几何 |
| TapeStitch_Front | Closure | CURVE | Stitch | 基础几何 |
| TapeStitch_Rear | Closure | CURVE | Stitch | 基础几何 |
| TapeWeave_0 | Closure | MESH | TapeThread | ARRAY |
| TapeWeave_1 | Closure | MESH | TapeThread | ARRAY |
| TapeWeave_2 | Closure | MESH | TapeThread | ARRAY |
| TapeWeave_3 | Closure | MESH | TapeThread | ARRAY |
| Teeth_0_0 | Closure | MESH | ToothAlloy | ARRAY / BEVEL / WEIGHTED_NORMAL |
| Teeth_0_1 | Closure | MESH | ToothAlloy | ARRAY / BEVEL / WEIGHTED_NORMAL |
| Teeth_0_2 | Closure | MESH | ToothAlloy | ARRAY / BEVEL / WEIGHTED_NORMAL |
| Teeth_0_3 | Closure | MESH | ToothAlloy | ARRAY / BEVEL / WEIGHTED_NORMAL |
| Teeth_1_0 | Closure | MESH | ToothAlloy | ARRAY / BEVEL / WEIGHTED_NORMAL |
| Teeth_1_1 | Closure | MESH | ToothAlloy | ARRAY / BEVEL / WEIGHTED_NORMAL |
| Teeth_1_2 | Closure | MESH | ToothAlloy | ARRAY / BEVEL / WEIGHTED_NORMAL |
| Teeth_1_3 | Closure | MESH | ToothAlloy | ARRAY / BEVEL / WEIGHTED_NORMAL |
| Thrust_FL | Casters | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| Thrust_FR | Casters | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| Thrust_RL | Casters | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| Thrust_RR | Casters | MESH | GraphiteMetal | BEVEL / WEIGHTED_NORMAL |
| Tire_FL_A | Casters | MESH | TireCompound | BEVEL / WEIGHTED_NORMAL |
| Tire_FL_B | Casters | MESH | TireCompound | BEVEL / WEIGHTED_NORMAL |
| Tire_FR_A | Casters | MESH | TireCompound | BEVEL / WEIGHTED_NORMAL |
| Tire_FR_B | Casters | MESH | TireCompound | BEVEL / WEIGHTED_NORMAL |
| Tire_RL_A | Casters | MESH | TireCompound | BEVEL / WEIGHTED_NORMAL |
| Tire_RL_B | Casters | MESH | TireCompound | BEVEL / WEIGHTED_NORMAL |
| Tire_RR_A | Casters | MESH | TireCompound | BEVEL / WEIGHTED_NORMAL |
| Tire_RR_B | Casters | MESH | TireCompound | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_0 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_1 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_10 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_11 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_12 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_13 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_14 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_15 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_2 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_3 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_4 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_5 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_6 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_7 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_8 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_0_9 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_0 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_1 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_10 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_11 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_12 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_13 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_14 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_15 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_2 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_3 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_4 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_5 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_6 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_7 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_8 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_1_9 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_0 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_1 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_10 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_11 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_12 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_13 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_14 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_15 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_2 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_3 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_4 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_5 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_6 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_7 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_8 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_2_9 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_0 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_1 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_10 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_11 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_12 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_13 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_14 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_15 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_2 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_3 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_4 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_5 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_6 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_7 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_8 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_0_3_9 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_0 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_1 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_10 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_11 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_12 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_13 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_14 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_15 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_2 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_3 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_4 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_5 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_6 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_7 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_8 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_0_9 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_0 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_1 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_10 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_11 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_12 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_13 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_14 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_15 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_2 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_3 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_4 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_5 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_6 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_7 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_8 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_1_9 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_0 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_1 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_10 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_11 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_12 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_13 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_14 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_15 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_2 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_3 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_4 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_5 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_6 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_7 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_8 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_2_9 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_0 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_1 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_10 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_11 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_12 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_13 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_14 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_15 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_2 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_3 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_4 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_5 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_6 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_7 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_8 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| TurnTooth_1_3_9 | Closure | MESH | ToothAlloy | BEVEL / WEIGHTED_NORMAL |
| WeaveCorner_0_0 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_0_1 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_0_2 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_0_3 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_0_4 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_0_5 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_0_6 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_0_7 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_1_0 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_1_1 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_1_2 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_1_3 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_1_4 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_1_5 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_1_6 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_1_7 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_2_0 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_2_1 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_2_2 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_2_3 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_2_4 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_2_5 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_2_6 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_2_7 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_3_0 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_3_1 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_3_2 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_3_3 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_3_4 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_3_5 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_3_6 | Closure | MESH | TapeThread | 基础几何 |
| WeaveCorner_3_7 | Closure | MESH | TapeThread | 基础几何 |
| WeltJoin_Front | Closure | MESH | EdgeRubber | 基础几何 |
| WeltJoin_Rear | Closure | MESH | EdgeRubber | 基础几何 |
| Welt_Front | Closure | CURVE | EdgeRubber | 基础几何 |
| Welt_Rear | Closure | CURVE | EdgeRubber | 基础几何 |
| ZipperTape | Closure | MESH | WovenTape | BEVEL / WEIGHTED_NORMAL |

以上分件均由本项目独立程序化建模，使用生成式 AI 辅助结构与参数设计。未借用外部素材。

## 创作归属与复核范围

本项目交付方负责本单原创模型、程序材质、控制、渲染和配套核验脚本的制作。以上使用许可由交付方就其原创部分作出，适用范围与限制见本文件首节。辅助生成、固定脚本测量和文档整理均按实际工具流程记录，不作另行人工签署或人工逐件核验的声明。附带的 probe.py 用于在独立副本中复核参数和实际几何，不参与正常开模。
