<p align="center">
  <a href="https://github.com/PnX-HKUSTGZ/rmvision_dart" title="查看 PnX 飞镖视觉项目">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="images/firefly-dart-still.jpg" />
      <img src="images/firefly-dart.svg" width="100%" alt="blademaster679 · AI student at HKUST(GZ) · 一束萤光飞向 RoboMaster 赛场。绿框跟踪引导灯，飞镖的两片舵面偏转，金色准星重新对准装甲板。" />
    </picture>
  </a>
</p>

[发射架视觉](https://github.com/PnX-HKUSTGZ/rmvision_dart) · [机载绿灯识别](https://github.com/blademaster679/maixcam2_dart_vision) · [舵机台架](https://github.com/blademaster679/maixcam2_dart_servo)

<details>
<summary>为什么绿框跟上了，准星还在原地？</summary>

相机跟踪绿灯，飞镖瞄准灯上方的装甲板。基地检测模块横移时，绿框先跟过去，飞镖转向还需要一点时间。

<picture>
  <source media="(max-width: 540px)" srcset="images/dart-frames-mobile.svg" />
  <img src="images/dart-frames.svg" width="100%" alt="三个镜头依次放大目标横移、舵面偏转和重新对准的瞬间。" />
</picture>

- **4.2 秒**　绿框跟着灯右移，准星还在左边。
- **5.3 秒**　绿色舵面偏转，虚线标出原位。
- **7.3 秒**　舵面回中，准星重新对准装甲板。

发射架结合相机图像和 Livox 点云估计目标的方向和距离。机载 MaixCAM2 只跟踪绿灯中心，金色准星用来说明瞄准位置。舵机台架用于单独测试舵机动作。

基地末端移动目标的外观和移动方式参考 [RMUC 2027 规则手册 V1.0.0](https://bbs.robomaster.com/wiki/20204847/1969149?source=7) 图 4-13 和第 5.7.3 节。

</details>

<sub>RMUC 2027 · 动画时序与舵面偏角仅作示意。</sub>

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: no-preference)" srcset="images/guangzhou.svg#stars" />
    <img src="images/guangzhou.svg" width="100%" alt="广州夜空中的 GitHub 贡献图。每颗星代表一天，星点越亮，当天的贡献越多。" />
  </picture>
</p>

<details>
<summary>一颗星代表一天 · 贡献与常用语言</summary>

从左到右，每列代表一周，从上到下是周日到周六。星点越亮，当天的 GitHub 贡献越多。

<p align="center">
  <img src="images/contribution-graph.svg" width="100%" alt="过去一年的 GitHub 贡献记录" />
</p>

<p align="center">
  <img src="images/streak.svg" width="100%" alt="累计贡献与连续贡献天数" />
</p>

<p align="center">
  <img src="images/top-languages.svg" width="100%" alt="公开仓库常用编程语言" />
</p>

</details>
