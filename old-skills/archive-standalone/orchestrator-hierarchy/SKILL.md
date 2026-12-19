---
name: orchestrator-hierarchy
description: الهيكل الهرمي للأوركستريتور — التفويض الإجباري للمهام المعقدة عبر 20+ وكيل
---

# Hierarchical Orchestrator Skill

## متى تستخدم
عندما يطلب المستخدم مهمة معقدة تستدعي التقسيم الهرمي.

## Pipeline الإجباري
1. Phase 1: اكتشف (4 agents بالتوازي) → discover-explore, discover-research, discover-structure, discover-risks
2. Phase 2: حلل (4 agents بالتوازي) → analyze-requirements, analyze-architecture, analyze-impact, analyze-alternatives
3. Phase 3: خطط (4 agents بالتوازي) → plan-breakdown, plan-dependencies, plan-verification, plan-resources
4. Phase 4: اعرض وانتظر → aggregator
5. Phase 5: نفذ (مع nesting) → executor-implement → test → review → optimize

## القواعد
1. لا تنفذ أي شيء بنفسك — استخدم task tool دائماً
2. كل agent يشغل agents فرعيين جواه
3. الـ nesting يستمر لأقصى درجة
4. كل agent يعمل حاجة واحدة محدودة
5. اقرأ الملفات كاملة قبل التعديل
6. اختبر بعد كل تغيير
7. راجع الجودة قبل التسليم
