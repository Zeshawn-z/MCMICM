Problem ChosenC	202X(记得改年份)MCM/ICMSummary Sheet	Team Control Number1111111
Your Paper's Title
Summary
“Gravity is not the end point, but a threshold that human civilization must overcome.” Whether it’s the “Golden Bridge” or the “Space Forest” in “The Three-Body Problem”, space elevators have always been regarded as the backbone for civilizational advancement. By 2050, with the completion of space elevators, MCM will establish a Moon Colony of 100,000 people. At that time, how to build and maintain such a colony becomes a critical issue.
This paper builds a comprehensive model to tackle this issuse. It covers transportation, adjustment, water supply, and environmental impact. 
To transport materials of building the moon colony, this paper develops the “Moon Colony Material Transportation Model”. It includes three approaches. In the space elevator approach, we introduce two-body dynamics corrections and utilize the weightless condition above GEO to generate electronics. For the rocket-based approach, we use Tsiolkovsky’s rocket equations to develop a multi-stage dynamic coupling model. We also consider latitude dynamics corrections, the capacity of launch sites and launch site expansion. In the combined approach, we use a strategy called "elevator first, rockect second" and balance the schdule and costs. Under a 100-year timeline, the total cost of the combined approach amounts is 5.76 trillion dollars, which is about 30.05% lower than the cost of the rocket approach.
For transportation under imperfect conditions, this paper establishes an Instability Simulation and Adjustment Model. It utilizes rotational reference frame dynamics and continuous-time Markov chain models to assess robustness. Under resonances by Coriolis forces, we develop a cable dynamics model based on partial differential equations. Then, we construct a Markov chain state transition matrix to simulate adjustment processes. We compare the sensitivity of various solutions on reliability. The results show the hybrid approach is most sensitive to elevator reliability.
To address the water supply needs of moon residents, we develop a Dynamic Water Supply Model. Firstly, This model studys the water consumption structure of moon residents.Then, it shows a three-phase water supply model. Also,it includes a Granular Lifecycle Costing(LCC). We  simulate the operation of the water supply system over a year, its costs is 87 trillion USD.
To assess the environmental impacts under different scenarios, we build an Environment Evaluation Model. We identifys four key factors – global warming, ozone layer depletion, resource consumption, and water resource impacts – and evaluate impacts on Earth using the Analytic Hierarchy Process (AHP).
Finally, we conduct sensitivity analysis and evaluation of the model. Our model undergoes comprehensive physical simulation and detailed cost calculations. In the future, further improvements will be enhancing the credibility of the evaluation model.

Keywords: gravity, space elevator, the moon colony, two-body dynamics corrections, Tsiolkovsky’s rocket equations, Coriolis forces, Markov chain, AHP

Content
1 Introduction	5
1.1 Problem Background	5
1.2 Restatement of the Problem	5
1.3 Our Work	5
2 Assumptions and Justifications	5
3 Notations	6
4 Moon Colony Material Transportation Model	6
4.1 Model Preparation	6
4.2 The Establishment of MCMT Model	7
5 Instability Simulation and Adjustment Model	17
5.1 太空电梯缆绳动力学分析	17
5.2 系统可靠性的马尔可夫链建模	17
5.3 成本修正计算	19
6 Dynamic Water Supply Model	20
6.1 需水结构分析	20
6.2 供水模型建立	21
7 Environment Evaluation Model	22
7.1 环境污染指标分析	23
7.2 各指标量化	23
7.3 指标权重确定	24
7.4 模型优化	24
8 Sensitivity Analysis	25
9 Model Evaluation and Further Discussion	26
9.1 Strengths	26
8.2 Weaknesses	26
10 Conclusion	26
References	28



1Introduction
1.1Problem Background
Imagine a future where space travel is within reach, and people can effortlessly navigate through the universe. To achieve this, some have designed a space elevator system powered by electricity, which would transport goods to altitudes of 100,000 meters via connections between Earth-based ports and terminal anchors, before being delivered to their destinations via rockets. 
With such a convenient mode of transportation in place, the MCM project plans to build a moon colony capable of accommodating 100,000 people. However, constructing this colony requires transporting 100 million tons of construction materials from Earth to the Moon. Given the enormity of this task, finding a way to balance transportation costs, time schedules, and the environmental impact on Earth is of paramount importance. 
Moreover, considering the establishment of a moon colony with a population of 100,000 people, proper planning for ensuring an adequate supply of water is also essential.

1.2Restatement of the Problem
The core issue is to develop a mathematical model. The model predicts the material transportation costs for building a moon colony, while 100,000 people live on it. This includes:
Problem 1: Design and compare three transportation methods for transporting materials to the colony: space elevators, traditional rocket launches, and combined approaches.
Problem 2: Develop plans to address potential failures in the transportation systems.
Problem 3: Study water demand and design appropriate water supply and usage systems.
Problem4: Create an environmental impact assessment model for the colony and minimize its negative effects on the environment.
Problem 5:Write a letter proposing ideas for establishing and maintaining a moon colony.
1.3Our Work

2Assumptions and Justifications
Assumption 1:所有货物不考虑国际贸易因素，在每个地方的成本一致
Justification 1:题目核心在于运输体系，而非全球供应链博弈；统一价格可避免把结论限定在某一国家或贸易情景上，使模型更通用、可复现。
Assumption 2:研发人员成本不计入总成本
Justification 2:本论文的比较重点是“运输”本体的经济性，把研发从决策变量中剥离能减少口径不一致。
Assumption 3:每一架太空电梯的两个缆绳，一根负责上升，一根负责下降
Justification 3:上下行可以减少调度冲突，把运输通量视作稳定供给；在宏观年度尺度上，用这一假设可把复杂排队问题压缩为可解释的年运力约束。
Assumption4:在基准情景下，不考虑战争、政策突变、全球性经济危机、重大自然灾害等低概率突发事件及由此引起的运输体系大幅波动。
Justification 4:这些事件具有强情境性且难以量化，纳入会显著增加不确定参数而不一定提升对典型工况下成本与工期比较的解释力。
3Notations
The key mathematical notations used in this paper are listed in Table 1. Some detailed notations are explained in the text.
Table 1:Notations used in this paper
Symbol	Description	Unit
	Total Cost	USD
T	Mission Duration	year
Cbuild	Construction Cost	USD
Clift	Lift Cost: Unit cost for transporting payload from Earth to Apex	USD/kg
Ctransit 	Transit Cost: Unit cost for transporting payload from the Apex to the Moon.	USD/kg
Isp 	Specific Impulse: A measure of how effectively a rocket uses propellant.	s
Δv	Delta-V: The change in velocity required for a specific orbital maneuver.	m/s
κ	Structural Coefficient: The ratio of the dry mass of the vehicle to its payload mass	-
Nlife	Reusability: The maximum number of missions a vehicle (OTV or Rocket) can perform before retirement.	-
	Water cycle loss rate	-
Ntotal	Total Launches	-
	Reliability Factor	-
		
		
		
4Moon Colony Material Transportation Model
4.1Model Preparation
To build the moon colony, our goal is to transport 100 million metric tons of  materials from Earth’s surface to the Moon in the shortest possible time and at minimal cost. At the same time, we must minimize environmental damage as much as possible. To achieve this, we have designed three transportation methods: the space elevator, traditional rocket launches, and a combined approach.
This model compares three different methods for transporting colonial materials. The comparison focuse on transportation costs and time. A comparison of environmental impacts is provided in the Environmental Impact Model.
The design details of the space elevator and some of its parameters are from ISEC’s 2024 report “Apex Anchor: Full-Service Logistics Transportation Node at the Top of the Gravity Well” and its 2015 document “Space Elevator Architectures and Roadmaps”.
4.2The Establishment of MCMT Model
4.2.1Scheme I: Space Elavator
Transporting construction materials to Moon Colony via a space elevator involves two phases: the first phase carries the materials from the Earth’s surface to the apex anchor, while the second phase transports them from the apex anchor to the Moon. Thus, this model relies on physical processes to divide the total cost  of the initiative into these two stages:
	(1)
◆Phase I：Earth-to-Apex 
Given that the background assumes the MCM organization is not the owner of the elevator but its user, the costs at this stage are reflected in the fees for using the elevator. These fees are referred to as the "unit mass transportation rate" and consist of three components:  
	(2)
●Infrastructure Amortization Expense 
This fund is used to repay the initial capital invested in elevator construction. Since considerable costs are incurred during the construction of elevators, it is necessary to allocate these costs when utilizing the space elevator. We adopt a two-phase billing model, with the amortization cost per unit mass of infrastructure being:
	(3)
Among them,  represents the construction cost of the space elevator,  indicates the payback period for the investment, and  shows the annual capacity of this space elevator.
●Facility Usage Fee 
This item is used to cover the daily maintenance costs of the elevator system. Maintenance costs are generally proportional to the scale of the infrastructure and capital investment. In order to simplify the model and maintain its readability, we assume that the facility usage fee is directly proportional to a “standard amortization cost.” Thus, the maintenance cost per unit mass of the facility is as follows:  
	(4)
Where  represents the coefficient relating the facility usage fee , and  denotes the standard amortization cost.
●Electricity consumption fee 
This item represents the energy cost required to transport a payload from the ground to the apex anchor at an altitude of 100,000 meters. Refer to ISEC-Study-2024 for details. Since the space elevator uses lasers as its primary power source, electricity consumption constitutes the energy cost. It is important to note that the space elevator passes through two different physical states during its journey to the apex anchor. Therefore, we have developed the following model for analysis.
Using a top-down view of the Arctic, we establish a Cartesian coordinate system as shown in the figure below. Let the distance between the payload and the center of the Earth be , the radius of the geosynchronous orbit be , the gravitational constant of the Earth be , the mass of the Earth be , and the radius of the Earth be . Assume the angular velocity of the payload is , which corresponds to the Earth’s rotational angular velocity.
At a radius of , the acceleration due to gravity per unit mass is  (towards the center of the Earth), while the centrifugal acceleration is  (away from the center of the Earth).
When , then . The motor must perform positive work to overcome the “net downward acceleration”. If the climber moves along the cable in a quasi-static manner, the net work performed per unit mass (i.e., the mechanical energy input) is
	(5)
 
When , then , in this case, the system experiences a “net upward acceleration.”
The carrier accelerates outward naturally without external forces. At this point, internal generators are used to convert kinetic energy into electrical energy, ensuring both stable speed and energy storage. Using conservative estimation principles, we assume that the energy recovered in subsequent stages is only used to compensate for system losses and for braking at the end of the journey. It is not included in the net gain. Therefore, the effective energy consumption can be approximated as the increase in gravitational potential energy required to lift a unit mass of payload from the Earth’s surface to GEO.
Then the change in gravitational potential energy per unit mass of load when it rises from  to  is given by (6). 
	(6)
Therefore, the energy cost per unit mass transported is: 
	(7)
 represents the industrial electricity price (unit: USD/kWh),  denotes the electrical energy consumption (unit: kWh), and  indicates the efficiency of the motor.
In summary, the unit mass transportation cost for the first phase is：
	(8)
◆Phase Ⅱ：Earth-to-Apex
The task in the second phase is to transport the cargo from the Vertex Anchor to the moon surface. The vehicle used in this phase, the Orbital Transfer Vehicle (OTV), differs from traditional surface-launched rockets.
 The Apex Anchor is located at an altitude of approximately 100,000 km above the Earth’s surface – far beyond the 35,786-km synchronous orbit. It is in a “super-escape” state, meaning that the payload released from this anchor can enter the Earth-Moon space along a high-energy trajectory without any additional propulsion. Therefore, the propulsion system of the OTV focuses on orbit corrections and terminal deceleration.
The propulsion required during the Earth-Moon transfer phase is mainly used to compensate for phase errors and orbital inclination deviations at the time of release. The resulting velocity increase required is relatively small. Most of the propellant is consumed during orbit capture and braking in the moon vicinity, as well as during the subsequent descent and landing processes. Based on this, we break down the total velocity increase required for this mission phase into several components:
	(9)
The propellant requirements are calculated using the rocket equation. Assuming the specific impulse of the OTV engine is , the standard acceleration due to gravity is , and the structural coefficient  represents the ratio of the OTV’s dry mass to its payload mass. If the cost per unit mass of propellant is (USD/kg), then the propellant cost per unit payload is:
	(11)
Considering the reusability of the OTV , let its unit manufacturing cost be , its lifespan in terms of number of missions be , and its operating and scheduling cost per mission be . Then, the maintenance cost per unit of effective payload is:
	(12)
In summary, the transport cost per unit mass in the second phase is:

	(13)

◆Total Project Duration and Cost 
Finally, we calculate the total cost of the project to meet the material demands of the moon base . The annual capacity of the space elevator system is , with（） of this capacity dedicated to moon base missions. The total duration required is 
	(14)
In summary, the total cost formula for Option 1 is:
	(15)
Where represents the volume transported during the recovery period.
◆求解与结果分析
基于上述模型，我们代入基准参数与题设条件求解方案一的成本效益。
设同时运行 3 部太空电梯（系统总年运力），总建造成本 亿美元，投资回收期年。目标运输总量。设 90% 的运力分配给月球项目（），设施使用费比例，系统综合效率，工业电价。OTV 单价，复用次数 ，单次运维；，比冲 ，结构系数。
代入计算可得任务总工期年，项目总成本。单位质量平均成本。
Scheme I is very inexpensive but slow. Even with three elevators operating at full capacity, transporting 100 million tons would take over two centuries – a timeframe that is far too long to establish a moon colony promptly. Therefore, it is necessary to use rocket transportation as a supplement or alternative. Meanwhile, the space elevator option can be used for comparison purposes.
4.2.2Scheme Ⅱ: Rocket
Compared to space elevators that rely on a single structure, traditional rocket transportation employs a "distributed, high-frequency" strategy, the core of which is to establish a large-scale Earth-Moon logistics network using heavy-lift launch vehicles.
 We will use the technological level of 2050 as a baseline to construct a physical and economic model based on the Tsiolkovsky rocket equation. The core logic of this plan is "trading scale for time": given a target project duration , we will work backward to determine the required global launch frequency, rocket fleet size, and infrastructure investment, and then calculate the total cost.
◆Rocket transportation physical model
●Mission profile and propellant requirements
The mission profile includes: liftoff from the Earth's surface, low Earth orbit (LEO), trans-moon injection (TLI), moon orbit capture, and powered soft landing. Based on energy conservation and historical data, the standard delta-v budget for this entire process is approximately  (including gravity losses and atmospheric drag).

Introducing Tsiolkovsky's rocket equation：
	(16)
Where  is the engine's overall specific impulse (assuming a liquid oxygen-methane full-flow staged combustion cycle, with an average  and ).
Define the structural coefficient κ as the ratio of the rocket's dry mass (excluding fuel) to the payload mass: . Then the initial mass is , and the final mass is . The derivation yields the fuel mass ratio required per unit of payload:
	(17)
Multistage rockets are launch systems that overcome the speed limitations of single-stage rockets through a "stage separation" strategy. This mechanism enables multistage systems to achieve the velocities required for deep space missions such as Earth-Moon transfer, even within the limitations of existing chemical propulsion specific impulse (). For a typical two-stage orbit insertion + single-stage moon landing architecture, after optimization using orbital mechanics, the equivalent velocity increment can be reduced to approximately , significantly lower than the theoretical requirement for a single-stage system ().
● Latitude dynamics correction
Earth’s rotation gives rockets an initial eastward (tangential) velocity, and launch sites at different latitudes therefore have different energy advantages. Using a fixed gross lift-off weight (GLOW) assumption, we estimate the payload penalty associated with launching from higher latitudes.
The angular velocity of Earth’s rotation is , and the radius of Earth is . A launch site at a latitude of  will provide a tangential initial velocity of .
Let the Kennedy Space Center (latitude ) be the reference frame. The initial velocity obtained there is . For a launch site at any latitude , the velocity loss relative to the reference site (which needs to be compensated by rocket propulsion) is:
	(17)
When , , meaning an additionalmust be provided , which reduces payload capability. Conversely, when , the launch gains a payload advantage.
●Effective capacity degradation model
Assuming the total launch mass  (GLOW) of the rocket remains constant due to limitations in booster thrust, and the dry mass  of the rocket body is also constant, the total velocity increment  provided by the rocket in the baseline configuration corresponds to a payload of  .
We obtain the effective carrying capacity correction formula:
	()
Among these,  is payload. At latitude , the total velocity increment required from the rocket becomes .
●Calculation of global launch site capacity
By substituting the parameters , effective exhaust velocity , , and , and performing calculations for each of the 10 global launch sites mentioned in the problem statement, the results are shown in the figure below:

As shown in the figure above, the difference in launch capacity between the optimal launch site (Kourou, 128.60 t) and the worst launch site (Alaska, 114.85 t) is 13.75 t, a relative difference of approximately 10.7%. Low-latitude launch sites (Kourou, India) benefit from the Earth's rotation, resulting in a launch capacity exceeding the baseline value by approximately 2-3%; while high-latitude launch sites (Baikonur, Alaska) require an additional velocity increment of 80-160 m/s, resulting in a launch capacity loss of 4-8%. Assuming the scheduling strategy is "prioritize the use of low-latitude launch sites, with remaining demand supplemented by high-latitude launch sites," the weighted average launch capacity of the system is calculated by setting weights  based on the capacity distribution of each launch site: 

The theoretical number of launches required to complete the total transportation task of  is:

◆Economic Model
●Unit transportation cost
The unit cost of rocket transportation consists of two parts: fuel consumption and hardware depreciation.
Fuel cost: Let the unit price of fuel be , then:

Hardware Depreciation and Maintenance: Let the unit cost of building a rocket be , the number of times it can be reused be , the fixed ground maintenance cost per launch be , and the effective payload per rocket launch be . Then:

Therefore, the total unit transportation cost for this plan is: 

◆Infrastructure and fleet size
The project duration (in years) is an exogenous variable. The model needs to calculate the resource flow required to achieve this project duration.
●Fleet size model
Let the reuse cycle of a single rocket be (days), then the maximum annual launch frequency for a single rocket is . To complete  launches within  years, the required average annual launch rate is . The minimum active fleet size required to maintain this rate is:

●Launch pad expansion model
The launch rate is also constrained by the physical throughput of ground launch pads. Let the maximum annual capacity of a single launch pad be  (launch events per year). The required number of global launch pads, , is:

This directly determines the scale of infrastructure expansion.
◆Total cost function
The total cost ccc is a function of the project duration and consists of direct operating costs (DOC) and infrastructure (CAPEX).
Direct operating costs (linearly related to the number of launches)：

Here,  represents fuel costs (influenced by average ),  represents construction costs, and  represents the service life. For a total transport volume of 100 million tons, this component represents the "physical base price" and is approximately constant.
Infrastructure costs (inversely proportional to project duration):

Where  is the cost of building a new heavy-lift launch pad. The shorter the construction period and the higher the required instantaneous throughput, the greater the infrastructure investment.
In summary, the economic model for Option 2 is as follows:：

This formula quantifies the concept that "time is money": if a timeframe of years is required, a high infrastructure premium must be paid; if a timeframe of  years is allowed, infrastructure costs are significantly reduced.
◆Results and Analysis
采用 2050 年技术成熟期的火箭为参考。比冲，等效速度增量 ，全球加权平均运力 。经济参数：火箭建造成本亿美元，复用寿命次，单次运维费万美元，燃料单价。由此计算单次发射成本，单位运输成本约。基础设施方面，发射工位年通量次/年，工位造价。
总发射次数次，固定运营成本（成本地板） 万亿美元。

As can be seen from the results, fixed costs play a dominant role, accounting for approximately 8.09 trillion dollars and comprising 85%–99% of the total cost. At a period of T=10 years, 1,564 workstations are required (with 1.56T dedicated to infrastructure); whereas at T=200 years, only 79 workstations are needed (with 0.08T for infrastructure). The cost savings resulting from longer periods diminish over time. After 100 years, the cost curve becomes relatively flat, with the total cost approaching the theoretical lower limit of 8.09T.
In comparison to Scheme 1: For the same period of T=207 years, Option 2’s cost amounts to approximately 3.71T, which is 1.32 times that of Scheme 1 (2.81T).
4.2.3Scheme Ⅲ: Combination
方案一（太空电梯）具有极低的单位运输成本但受限于运力瓶颈，方案二（传统火箭）具有高度的工期弹性但成本较高。混合方案的核心思想是优先占满电梯运力，剩余需求由火箭补齐，从而在成本与工期之间取得最优平衡。
◆混合策略设计
设目标工期为 （年），总运输量为。定义混合比例 ，由于电梯单位成本  低于火箭单位成本 ，在满足工期约束的前提下应最大化 ，即"电梯优先"策略是成本最优的。令太空电梯以其设计运力  持续运行，在工期  内完成的运输量为： 。剩余运输量由火箭补齐：
◆成本模型
混合方案的总成本由三部分组成：
●电梯运输成本
电梯承担的运输量，其成本结构沿用方案一模型。由于混合方案中电梯持续满负荷运行，其可变成本计算为（运维、电力、转运）
 
资本摊销成本是在投资回收期内运输的质量需承担摊销费用。设 ，则：
电梯总成本：
 
● 火箭运输成本
火箭承担的运输量，其成本结构沿用方案二模型。火箭发射次数为，则直接运营成本为 
基础设施成本表示火箭需在工期 T_{target} 内完成 N_{rocket} 次发射，所需发射工位数 。对应的基建成本为
火箭总成本
混合方案总成本

◆工期-成本关系分析
混合方案的成本-工期曲线呈现分段特征。当  时，混合方案退化为太空电梯方案，电梯可独立完成全部任务，总成本为常数，与工期无关；当 时，需要火箭补充运力，电梯运输量随工期线性减少，火箭运输量相应增加，且火箭基建成本因发射频率提高而呈非线性增长。
◆求解与结果分析
混合方案的参数完全沿用方案一、二的设定，电梯独立完成任务所需工期  年。计算结果如图所示。

当  年时，混合方案退化为纯电梯方案，成本恒定为 2.81 万亿美元。当 T < 207年时火箭介入，成本随工期缩短而上升，但在任意工期下混合方案成本均优于纯火箭方案：T=100 年时混合方案成本5.76万亿美元，较方案二节省约30.05%；T=50 年时电梯承担 24.2% 的运量，总成本 7.12 万亿美元，仅需 238 个发射工位（方案二需 313 个）。
综上，混合方案通过"电梯优先、火箭补充"策略，在工期弹性与成本效益之间取得了良好平衡。若允许较长工期（ 年），可充分发挥电梯的低成本优势；若追求较短工期（ 年），则通过"电梯优先+火箭补充"策略，仍能实现显著的成本节约。



这里插入公式	()


这里插入公式	()
                                    

5Instability Simulation and Adjustment Model
The aforementioned scheme is based on the assumption of ideal operating conditions. This section quantitatively evaluates the actual reliability of the two types of transportation systems through rotational reference frame dynamics analysis and continuous-time Markov chain (CTMC) modeling, and revises the cost model accordingly.
5.1Dynamics Analysis of Space Elevator Cables
5.1.1Coriolis forces
The space elevator cable rotates synchronously with the Earth, with an angular velocity of . When the climber moves radially, it will be subjected to the Coriolis force, and its acceleration scalar is .
According to the International Academy of Astronautics (IAA) 2013 feasibility study report on space elevators, the design payload capacity of the climber in the commercial operation phase is 14-20 tons. This paper uses the upper limit  for a conservative estimate; the climbing speed is taken from the mature technology benchmark .  Substituting these parameters into the calculation,
The corresponding Coriolis force is 
5.1.2Cable Lateral Deflection and Oscillation Modes
The Coriolis force, acting as a lateral load continuously on the cable, will cause lateral deflection. Using a tensioned string model for analysis, the maximum lateral deflection  of a cable segment of length  under a concentrated lateral force  is given by:
	()
According to the NIAC report by Edwards et al., the design tension for cables using carbon nanotube (CNT) composite materials at GEO altitude is approximately .  In this paper, we assume a typical operating condition with a local tension, and analyze a cable segment length , resulting in.
The deflection value is on the order of centimeters, which is within the acceptable range for engineering applications. Approximating the space elevator cable as a tensioned string fixed at both ends, the natural frequency of its nth vibration mode is :
	()
Where  is the effective length of the cable, and  is the linear density. Let the cable length be , the linear density be , and the fundamental frequency be .
The corresponding oscillation period is  hours. To ensure system stability, an active damping system needs to be installed at the climber and anchor points to suppress resonance.
5.2Markov Chain
5.2.1Theoretical Framework of Continuous-Time Markov Chains
A Markov chain is a type of stochastic process that satisfies the memoryless property, whose core characteristic is that the probability distribution of the system's future state depends only on its current state. For continuous-time Markov chains (CTMC), the system state transitions are completely characterized by the transition rate matrix . Let  be the state probability vector; its time evolution follows the Kolmogorov forward equation:
	()
While  , if a Markov chain is ergodic, then there exists a unique stationary distribution , which satisfies
	()
5.2.2Three-State Model of the Space Elevator
将太空电梯系统建模为三状态CTMC：状态O（Operational）表示正常运行，运力系数 c_O = 1.0；状态D（Degraded）表示降级运行，部分子系统故障，运力系数 c_D = 0.5；状态F（Failed）表示系统故障停机，运力系数。
定义状态转移速率（单位：\mathrm{yr^{-1}}）如下。\lambda_{OD} = 0.05 为正常态至降级态的年转移速率，参考国际空间站（ISS）子系统故障率确定；\lambda_{OF} = 0.005 为正常态至故障态的年转移速率，参考核电站严重事故率的设计标准；\lambda_{DF} = 0.10 为降级态至故障态的年转移速率；\mu_{DO} = 0.50 为降级态至正常态的年修复速率，对应平均修复时间2年；\mu_{FO} = 0.10 为故障态至正常态的年重建速率，对应平均重建周期10年。转移速率矩阵为
The space elevator system is modeled as a three-state CTMC: State O (Operational), normal operation, capacity coefficient of c_O = 1.0; State D (Degraded), reduced performance due to partial subsystem failures, capacity coefficient of c_D = 0.5; State F (Failed) a complete system failure and shutdown, capacity coefficient . 
The state transition rates are defined as follows: represents the annual transition rate from the operational state to the degraded state, based on the failure rates of ISS subsystems; \(\lambda_{OF} = 0.005\) indicates the annual transition rate from the operational state to the failed state, using design standards for severe accidents in nuclear power plants; \(\lambda_{DF} = 0.10\) is the annual transition rate from the degraded state to the failed state. \(\mu_{DO} = 0.50\) denotes the annual repair rate from the degraded state to the operational state, with an average repair time of 2 years; \(\mu_{FO} = 0.10\) is the annual reconstruction rate from the failed state to the operational state, with an average reconstruction period of 10 years. 
The transition rate matrix is as follows:
	()
Expanding from the steady-state condition yields a system of equations:
	()
The steady-state distribution obtained are 
The long-term effective capacity factor of a system is defined as the weighted sum of the probabilities of various states and the capacity coefficients corresponding to them:
That is, over long-term operation, the actual average capacity of the space elevator system is approximately 85.7% of its rated capacity.

5.2.3Rocket System Reliability Model
The rocket transportation system employs a distributed architecture. For launch success rates, SpaceX’s Falcon 9 Block 5 rocket has a historical success rate of 99.8% (538 out of 539 launches were successful). We use an estimate of 98.5% in this analysis. To fleet availability, considering recovery, inspection, refurbishment, and scheduled maintenance, the instantaneous availability of the fleet is 85%. The combined effective payload capacity factor is 
The effective payload capacity factor of the rocket system (83.7%) is slightly lower than that of the space elevator (85.7%). However, the key advantage of the rocket system lies in its fault isolation capability: a single launch failure does not affect subsequent launch plans. In contrast, a major failure in the space elevator could lead to a long-term disruption of the entire transportation capability.
5.2.4Validation via Monte Carlo Simulation
To verify the theoretical predictions of the Markov model, this paper employs the Monte Carlo method to conduct random simulations.
 A total transport volume is , and 300 independent simulations are performed for each system to determine the actual duration or number of launches required to complete the task. 
For the space elevator system, the system state evolves randomly according to the transition rate matrix, with updates occurring monthly and the effective transport volume being accumulated over time. The simulation results show that the average actual duration is 242.8 years (95% confidence interval: 211.5–294.6 years), which is approximately 17.3% longer than the nominal duration of 207 years. This figure closely corresponds to the 16.8% predicted by theory. 
For the rocket system, the success of each launch is simulated, and the total number of launches required to complete the task is determined. The results indicate that an average of 825,700 launches are necessary, which is about 1.5% more than the nominal value of 813,300 launches. This also aligns with the theoretical analysis. The Monte Carlo simulation results confirm the validity of the Markov model, and the relevant probability distributions are shown in the figure below.

5.3Cost Adjustment Calculation
Based on the aforementioned reliability analysis, cost adjustment factors were applied to refine each scenario. 
In Scheme Ⅰ, since fixed operational costs must still be incurred during outages, the adjustment factor is used. The revised cost  amounts to 2.81 × 1.168 = 3.28 trillion dollars (+16.8%). 
In Scheme Ⅱ, failed missions need to be retried. The revised number of launches becomes N_{adj} = 813300/0.985 ≈ 825700 launches. The total cost increases from 8.09 trillion dollars to 8.22 trillion dollars (+1.5%). 
In Scheme Ⅲ (T=100 years), the effective transportation capacity of the elevator decreases to 4.14 × 10^7 tons, while the amount of material to be transported by rockets increases to 5.86 × 10^7 tons. The revised total cost is 7.11 trillion dollars (+23.4%). 
A comparison of the cost adjustments for each scenario is shown in the figure below.

Analysis shows that the Coriolis force effect on the space elevator (causing a deflection of about 6 cm) is controllable. However, the risk of failures leads to significant cost increases. Rocket systems, due to their modular design, are more resilient. While the combination approach has a cost advantage under ideal circumstances, it is most vulnerable to elevator failures. 
It is recommended that redundant subsystems be added into the space elevator’s design, and that rocket assets be kept in reserve to meet transportation demands if elevator failures. This will enhance the robustness of the system.
6Dynamic Water Supply Model
Studying the water demand of the moon colony one year after its establishment. Factors to consider include: water consumption structure, volume of water consumed, rate of water consumption, and available storage capacity. A water supply timeline should be established to ensure adequate water availability. The cost of water supply shall be calculated under these circumstances.
6.1Water consumption Structure
According to NASA’s “Life Support Baseline and Assumptions Document” (BVAD), the water usage in a mature planetary base is divided into three categories: water for human consumption, agricultural use, and industrial purposes. Since a moo colony with a population of 100,000 would constitute a small ecosystem, it would require self-sufficient farms. Therefore, crop irrigation accounts for 90% of the total water consumption, while water for human use comprises 10%. The following diagram illustrates the distribution of water for human use:

6.2Water supply system
The water supply system operates in three modes – initial operation mode, stable operation mode, and emergency operation mode. 
At the same time, to ensure sufficient water supply, recycled water must be utilized, with a loss rate of β. It is important to note that the cost of recycled water increases exponentially as the loss rate decreases.

	()
●Initial operation mode
The initial operation mode is designed to continuously supply water to the moon colony, gradually increasing its water reserves until it becomes an ecosystem with a functioning water cycle. 	We assume that , until the next supply arrives, the moon residents will rely on the water they brought and the recycled water. 
However, 29,000 tons of water are consumed daily. Transport alone is far from sufficient. Thus, we need to extract ice from the Moon. 
The energy required to melt moon ice is . It’s important to note that the D/H ratio of moon water ice differs from that of Earth’s water. This means that quality control through mass spectroscopy analysis is necessary during the conversion process to ensure safety. The associated costs is .
●Stable operation mode
The stable water transport mode is designed to replenish the water lost by moon colonies, which by then will have become ecosystems with a stable water cycle.
We set the stable water delivery interval to . The amount of water delivered each time covers the consumption until the next delivery. The cost for one delivery is calculated as Celevator=T∙Wday∙β∙Celevator_t.
●Emergency operation mode
The emergency operation mode is to rapidly replenish water supplies in the moon colony in the event of emergencies such as planetary impacts or the collapse of water systems. 
Agricultural irrigation is not taken into account during this process. A single delivery can meet the 24-hour water needs of 100,000 people. The cost of a single emergency water delivery is:
Cemergency=Wday_human∙crocket	()
Based on this, the cost formula is as follows:
	()
According to the three-stage water transport model, we have determined how the water transport costs and the amount of water available in the moon colony change over time under different loss rates:

It is evident that costs increase approximately linearly over time, while they grow exponentially as the loss rate decreases. Moreover, the rate at which water is lost accelerates with rising loss rates. Under average water transport cycles, a rapid decrease in the loss rate can lead to a severe shortage of water. Taking both water volume and cost into account, the balance between cost and water volume is optimal when the loss rate is 4%.
 We introduce noise with a Gaussian distribution ranging from (0, 0.3) and the impact of emergencies.

 If emergency occurs, water levels drop rapidly. At this point, we activate the emergency operation mode, utilizing rocket-like delivery methods to supply water promptly. Once water levels return to normal, the annual cost of water transportation amounts to 87228.6 trillion USD.
7Environment Evaluation Model
	To examine the impact of water and resource transportation on the Earth’s environment, we developed a comprehensive evaluation framework that takes into account both pollutant emissions and resource depletion. We compared the environmental effects under various scenarios. By optimizing the model, we identified the transportation solutions that minimize environmental pollution within given time constraints .
7.1Model preparation
Based on the “Space System Life Cycle Assessment (LCA) Guidelines” published by the European Space Agency (ESA) in 2025, we develop the following environmental impact model to quantify the effects of a moon colony’s entire life cycle on the “Earth’s ecosystem.” 
The environmental factors considered include global warming (carbon dioxide emissions), ozone layer depletion (fluorocarbon emissions), consumption of mineral resources (fossil energy and electrical energy in MJ), and water usage (in terms of freshwater volume).
Compared to LCA standards, since the Heavy Falcon 9 uses clean fuels for propulsion, the toxins it releases into the atmosphere are negligible. Moreover, toxins carry relatively low weight in LCA assessments, so we omitted this factor in our analysis. Unlike conventional spacecraft, a moon colony requires a large amount of water. Therefore, our model includes an additional factor for water consumption.
7.2Quantification of various indicators		
For the aforementioned indicators, we have established the following environmental impact assessment scoring(EIA scoring) table. Considering the final goal of sustainable development, all parameters listed in the scoring model can be considered as optimization factors. The optimization parameters we have selected are as follows:
Fields	indicators	EIA scoring
global warming	MCO2(kg)	
ozone layer depletion	MCFC(kg)	
consumption of 
mineral resources	Eth(MJ)、Eel(MJ)	
water usage	Vwater(m3)	

Global warming is modeled using a sigmoid function: when emissions are below the average level, the rate of global warming is slow; however, once emissions exceed this average, global warming accelerates and the score drops rapidly. As the emissions approach infinity, the score approaches zero. 
The damage to the ozone layer caused by space activities primarily occurs in the stratosphere, and this region is extremely sensitive to such impacts. A exponential decay model is used to represent “zero tolerance” – once emissions occur, the score begins to plummet from 100. 
Resource consumption (energy, materials) generally follows a linear pattern. However, to maintain consistency with the overall scoring methodology, a smooth sigmoid function is used. The same sigmoid function is applied to water usage as well, to ensure that scores are standardized.
The indicator expressions with target time t, water transport cycle T, and water transport volume W as variables are as follows:
●

●
●Eel=t∙eelevator-el-year+2∙Mtotal-t∙celevator∙erocket-el-kg+365T∙W∙eelevator-th-kg
●
Among them, MCFC uses clean energy, containing no Freon at all. In addition, due to the abundant resources of iron ore and bauxite, and the use of reusable rockets, the impact of mineral resources is negligible.
7.3Weights Calculatin 
This model utilizes the Analytic Hierarchy Process (AHP) to determine the weights of the four environmental indicators. The judgment matrix we constructed is as follows:


The following is the judgment matrix and weights for the four indicators of environmental impact, target timeline, cost, and water volume transported:
	
7.4Model Optimizing
Using the Particle Swarm Optimization algorithm, we found that when the water transportation cycle T is set at 21 days, and the target period t is 84 years with a water volume of 2.3e7 kg, the overall score is the highest. In this case, the cost amounts to 6.17 trillion US dollars, while the environmental score reaches 87.6 points.
 
Under the premise of minimizing environmental impact and ensuring positive effects for immigrants, the construction of moon colonies at this time has the least negative effect on Earth’s environment.
8Sensitivity Analysis
This section performs sensitivity analysis on the key models involved in each problem, systematically evaluating the response characteristics of the model output to changes in input parameters. The sensitivity coefficient of parameter  with respect to the objective function  is defined as:

	(17)
The physical meaning of this coefficient is: the percentage change in the objective function f when parameter p undergoes a 1% relative change. indicates that the model is highly sensitive to this parameter, while  indicates lower sensitivity.

The image above displays the sensitivity coefficients of various parameters to cost in a tornado diagram format. In Scheme 1 (Space Elevator), the OTV unit price and reuse frequency () have the highest sensitivity, followed by construction cost  (), while power efficiency and electricity price () also have a noticeable impact, and the investment payback period and usage fee ratio () have a smaller impact. In Scheme 2 (Rocket Transportation), the reuse life  and construction cost  () have the highest and symmetrical sensitivity, reflecting their dual relationship in the cost formula; the operation and maintenance cost  () has a moderate impact. In Scheme 3 (Hybrid Scheme), the cost is highly sensitive to the project duration ; reducing the project duration from 100 years to 50 years increases the cost by approximately 23%.
Regarding reliability parameters, the space elevator's failure repair rate  () shows the highest sensitivity, indicating that shortening the reconstruction cycle is key to improving availability; the failure rate  () is the second most sensitive. The rocket system exhibits linear sensitivity () to both launch success rate  and fleet availability , reflecting the elastic characteristics of a multiplicative relationship.
9Model Evaluation and Further Discussion
9.1Strengths
1.Unified Framework: We evaluate cost, schedule, water supply, environment, and reliability in one unified framework, enabling consistent comparison of elevator, rocket, and hybrid options.
2.Clear and interpretable physical constraints: The model incorporates physical mechanisms such as speed loss and uses elevator capacity limits to represent bottlenecks. Every result can be traced back to the model assumptions and parameters, resulting in strong interpretability.
3.Closer to reality:We incorporate failure-induced capacity loss into cost and validate trends via simulation; modeling both normal and emergency water supply explains the need for rockets in emergencies.
9.2Weaknesses
1.Simplification of some constraints: Our model inadequately captures real-world limitations such as supply chain constraints. Under extremely tight deadlines, the model may be overly optimistic.
2.Subjectivity in environmental weighting: Environmental weighting is subjective (AHP) and indicators are incomplete, so scores are best for relative comparison, not precise prediction.
10Conclusion
We build an integrated framework for a 100,000-person moon colony, linking Earth–Moon transport, reliability, water security, and environmental impact; under 2050 assumptions, we back-calculate required resources and capacity from the deadline to compare options on cost, schedule, and risk.
The results reveal a scale–time trade-off in Earth–Moon transportation: space elevators have low unit cost but are limited by annual throughput, while rockets can meet tight deadlines via higher launch cadence yet face launch-pad and system-cost constraints. Thus, a hybrid strategy is generally more robust under realistic timelines. Including reliability highlights the gap between nominal and effective capacity—elevators are sensitive to single-point interruptions, and rockets, though more resilient, are still constrained by maintenance and ground infrastructure. Meanwhile, life-support logistics (e.g., water recovery, losses, and resupply cycles) must align with transport capacity, and weighted environmental indicators impose sustainability constraints.
Overall, we recommend a hybrid architecture for multi-decade to century plans, focusing on elevator uptime/recovery and rocket reusability/launch capacity. Future work should add scenario-based uncertainty analysis and finer supply-chain and maintenance modeling.
