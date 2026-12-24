<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="images/firefly-still.jpg" />
    <img src="images/firefly.svg" width="100%" alt="blademaster679 · AI student at HKUST(GZ) · Computer vision and robotics" />
  </picture>
</p>

<p align="center">
  <a href="https://github.com/PnX-HKUSTGZ/rmvision_dart" title="查看 PnX 飞镖视觉项目">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="images/dart-vision-still.jpg" />
      <img src="images/dart-vision.svg" width="100%" alt="RoboMaster 飞镖系统演示。基地检测模块向右移动，绿框跟踪下方的引导灯，飞镖两侧舵面偏转，金色准星重新对准上方装甲板。" />
    </picture>
  </a>
</p>

基地检测模块向右移动时，**绿框**跟着下方的引导灯，**金色准星**暂时留在原处。飞镖两翼后缘的绿色舵面偏转，机身随之转向。准星重新对准上方的装甲板后，舵面回中。

<sub>RMUC 2027 基地末端移动目标演示。动画时序和舵面偏转幅度仅作示意。</sub>

<details>
<summary>从发射架到飞镖，三份代码各做什么？</summary>

- **发射架视觉**用相机识别绿色引导灯，结合 Livox 点云估计目标的方向和距离。
- **机载视觉**在 MaixCAM2 上识别并跟踪绿灯中心。图中的金色准星用于说明瞄准位置，识别程序只跟踪绿灯。
- **舵机台架**用于单独测试舵机动作。动画用虚线保留舵面的原始位置，方便对照偏转前后的变化。

目标外观和移动方式参考[比赛规则手册 V1.0.0](https://bbs.robomaster.com/wiki/20204847/1969149?source=7)的图 4-13 和第 5.7.3 节。

</details>

[发射架视觉](https://github.com/PnX-HKUSTGZ/rmvision_dart) · [机载绿灯识别](https://github.com/blademaster679/maixcam2_dart_vision) · [舵机台架测试](https://github.com/blademaster679/maixcam2_dart_servo)

<p align="center">
  <img src="images/top-languages.svg" width="100%" alt="Top programming languages across my public repositories" />
</p>

<p align="center">
  <img src="images/streak.svg" width="100%" alt="Total contributions, current streak and longest streak" />
</p>

<p align="center">
  <img src="images/contribution-graph.svg" width="100%" alt="GitHub contributions over the past year" />
</p>

<!-- DAILY_QUOTE_START -->
<p align="center">
  <em>“In a world of change, the learners shall inherit the earth, while the learned shall find themselves perfectly suited for a world that no longer exists.”</em><br />
  — Eric Hoffer
</p>
<!-- DAILY_QUOTE_END -->
