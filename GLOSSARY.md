# Claude Orchestra

Pipeline that takes a research topic to a submitted paper: finding an idea, planning experiments and writing. Terms are shared by every project in `projects/`.

## Ideas

**Направление**:
A search area, e.g. "RL fine-tuning of VLA". It contains neither a hypothesis nor an experiment.
_Avoid_: тема (when the search area is meant), область

**Зерно**:
A raw thought that has not been checked yet. Nobody has looked for prior work or estimated what it costs.
_Avoid_: идея (for an unchecked thought), сырая идея

**Идея**:
An Зерно that passed the novelty and feasibility checks. It has a falsifiable hypothesis, a minimal experiment and named closest prior work.
_Avoid_: проект, тема

**Программа**:
An Идея planned for 6–12 months that yields at least two intermediate publications along the way (workshop → conference → extension).
_Avoid_: большая статья, долгострой

**Нечестное преимущество**:
What the researcher has that most labs lack, so others cannot do the work faster: a cheap fleet, students for real-world data collection at scale, a culture of preregistration and statistics.
_Avoid_: конкурентное преимущество, уникальность

**Экземпляр**:
One physical copy of a robot model, e.g. one particular SO-101 among several identical ones. Two Экземпляра of the same model can differ in calibration, wear and camera mounting.
_Avoid_: юнит, unit, робот (when one particular copy is meant), копия

**Виртуальный Экземпляр**:
A real Экземпляр whose software parameters (calibration, servo registers, latency) are changed to reproduce the measured parameters of another Экземпляр. It cannot reproduce backlash, assembly geometry or factory variation between servos.
_Avoid_: эмуляция, синтетический робот

**Карточка Экземпляра**:
A record of one Экземпляр's measured parameters: calibration, end-effector pose error at reference poses, tracking lag, dead zone, camera pose. It describes the Экземпляр and does not contain the policy's results.
_Avoid_: unit card (in the Russian text), паспорт робота

**Родной Экземпляр**:
The Экземпляр on which a checkpoint's training data was recorded.
_Avoid_: исходный робот, train-робот

**Флот**:
Up to 6 SO-101 arms with leader arms and cameras, run under one data-collection and evaluation protocol.
_Avoid_: парк роботов, кластер (for robots)

**План Б**:
A fallback paper that can still be published if the main hypothesis of a risky idea fails. Examples: a negative result, an analysis, a benchmark. A risky idea without a План Б is not accepted.
_Avoid_: запасной вариант, fallback (in the Russian text)
