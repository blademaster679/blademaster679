<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/dawn-dark.svg">
  <img src="images/dawn-light.svg" alt="blademaster — a maple ridge at first light" width="100%">
</picture>

<p align="center"><b>blademaster</b> · AI student at HKUST(GZ)</p>

我在学具身智能和智能体评测。把两段回放并排看，**你从哪一步看出了差别？**

<sub>Can a step away bring a robot closer?</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/crossing-dark.svg">
  <img src="images/crossing-light.svg" alt="Two small grid maps side by side. A small robot heads right toward a red maple leaf across a river; the bridge on the right map sits one row higher than on the left." width="100%">
</picture>

### 桥只挪了一格

两只机器人都想捡到红枫叶。它们只能上下左右走，一次一格，不能下水。唯一的区别是右图的桥高了一格。

**每走一步，都得离枫叶更近。** 它们把横向和纵向相差的格数加起来，算作距离。

<details>
<summary>右边那只卡在了第三步。能不能让它继续走，又不违反“每步都更近”？</summary>

**可以，换一种量距离的方法。**

站在河边，往右是水，往上走会让横竖相加的距离从 **4 格变成 5 格**。往下、往回也一样。按这个算法，它确实无路可走。

可要是从枫叶出发，沿能走的格子做一次广度优先搜索（BFS），给每格标上到终点的最少步数，同样往上走一步，剩下的路反而从 **6 步变成了 5 步**。

左图直走 6 步就到。右图的一条最短路是 `右右上右右下右右`，一共 8 步。机器人依然每步都在靠近枫叶。

</details>

### 从 [C++ 笔记](https://github.com/blademaster679/C-plusplus) 里挑两段

- [MiniDB](https://github.com/blademaster679/C-plusplus/tree/main/project) · 课上写的小数据库，能[解析 SQL](https://github.com/blademaster679/C-plusplus/blob/main/project/main.cpp)、[执行查询](https://github.com/blademaster679/C-plusplus/blob/main/project/data_manager.cpp)并输出 CSV。
- [汉诺塔](https://github.com/blademaster679/C-plusplus/blob/main/lab/lab0601.cpp) · 三个盘子要搬七步。递归展开到正中间的第四步，才轮到[最大的盘子](https://github.com/blademaster679/C-plusplus/blob/main/lab/lab0601.cpp#L20)。

我也在学机器人怎么认路。这里有两份我 fork 的学习资料：[ROS 2 与 Gazebo 仿真](https://github.com/blademaster679/pb_rm_simulation_learn) · [相机与激光雷达标定](https://github.com/blademaster679/livox_camera_lidar_calibration)。

<details>
<summary>GitHub 统计 · 语言与贡献记录</summary>

<br>

<p align="center">
  <img src="images/top-languages.svg" alt="Top languages">
</p>

<p align="center">
  <img src="images/streak.svg" alt="GitHub streak">
</p>

<img src="images/contribution-graph.svg" alt="Blademaster679's Contribution Graph" width="100%">

</details>

<br>

<!-- DAILY_QUOTE_START -->
<div align="center">
  <span style="font-size: 16px;">"To become what you are not, behave as you do not." - T.S. Eliot</span>
</div>
<!-- DAILY_QUOTE_END -->
