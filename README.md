# 🧭 مستودع مهارات كلود كود الشامل (Claude Skills Collection — New & Archived)

مستودع منظم يجمع **كافة المهارات الجديدة المدمجة والمحسّنة** جنباً إلى جنب مع **الأرشيف الكامل للمهارات القديمة** وفق مبدأ **عدم الحذف نهائياً (Zero Deletion)**، مع حفظ كافة الروابط النسبية والسكربتات التشغيلية والمراجع الملحقة.

A complete, organized archive containing both **consolidated/upgraded skills** (`new-skills/`) and the **original legacy skill archive** (`old-skills/`), preserving scripts, references, relative cross-links, and the comparative audit report.

---

## 📂 هيكل المجلدات (Repository Structure)

```text
claude-skills-collection/
├── README.md                                  # الدليل الرئيسي للمستودع
├── CATALOG.md                                 # فهرس شامل لكل المهارات مع روابط مباشرة
├── docs/
│   └── SKILLS_CONSOLIDATION_DEEP_AUDIT_50.md  # تقرير التدقيق والمقارنة المعمقة لـ 50 مهارة
├── new-skills/                                # المهارات الجديدة والمدمجة والنشطة
│   ├── consolidated/                          # 239 مهارة مدمجة ومهندسة من المهارات المتشابهة
│   ├── claude-extras/                         # 28 مهارة إضافية نشطة (delegate, wiki-*, unlazy, unslop)
│   └── nexus-wiki/                            # 12 مهارة متخصصة لبناء وتدقيق الويكي المعرفي
└── old-skills/                                # الأرشيف الكامل للمهارات القديمة قبل الدمج
    ├── archive-bundles/                       # 9 حزم مهارية كاملة (222 مهارة فرعية)
    ├── archive-standalone/                    # 337 مجلد مهارة أرشيفية مستقلة
    ├── skills-vault/                          # 9 مهارات تجارية وتسويقية مخصصة من الخزينة
    └── disabled/                              # 3 مهارات معطلة أو نسخ تجارب سابقة
```

---

## 📊 الإحصاءات الفعلية المؤكدة (Verified Inventory)

| القسم | المسار | العدد | الوصف |
|---|---|---|---|
| **المهارات الجديدة المدمجة** | [`new-skills/consolidated/`](new-skills/consolidated/) | **239** | مهارات موحدة مصممة ببروتوكولات تشغيلية واضحة وحدود استدعاء وتسليم (Handoffs & Boundaries) |
| **الإضافات النشطة** | [`new-skills/claude-extras/`](new-skills/claude-extras/) | **28** | مهارات التفويض متعدد الوكلاء (`*-delegate`)، `unlazy`، `unslop`، وأدوات `wiki-*` |
| **مهارات Nexus Wiki** | [`new-skills/nexus-wiki/`](new-skills/nexus-wiki/) | **12** | مهارات استخلاص المعرفة، التقييم، والتصنيع المعرفي ([INDEX.md](new-skills/nexus-wiki/INDEX.md)) |
| **الحزم الأرشيفية القديمة** | [`old-skills/archive-bundles/`](old-skills/archive-bundles/) | **9 حزم (222 مهارة)** | الحزم الأصلية (`engineering`, `engineering-team`, `marketing-skill`, `c-level-advisor`, `product-team`, `project-management`, `ra-qm-team`, `business-growth`, `finance`) |
| **المهارات الأرشيفية المستقلة** | [`old-skills/archive-standalone/`](old-skills/archive-standalone/) | **337** | النسخ الفردية الأصلية للمهارات قبل عملية الفحص والدمج |
| **خزينة المهارات المخصصة** | [`old-skills/skills-vault/`](old-skills/skills-vault/) | **9** | مهارات البيع والمحتوى المخصصة (بما فيها `IG Script Writer - Storytelling Frameworks`) |
| **المهارات المعطلة سابقاً** | [`old-skills/disabled/`](old-skills/disabled/) | **3** | نسخ احتياطية ومهارات متوقفة تاريخياً |

---

## 🔍 التدقيق والمقارنة بين الجديد والقديم

يمكنك قراءة الفحص التشريحي المفصل لـ 50 مهارة جديدة مقارنةً بأصولها القديمة عبر:
- 📄 [تقرير التدقيق الاستراتيجي والمقارنة المعمقة (50 مهارة)](docs/SKILLS_CONSOLIDATION_DEEP_AUDIT_50.md)
- 📚 [الفهرس الشامل لكل المهارات في المستودع](CATALOG.md)

---

## 🚀 طريقة الاستخدام والتثبيت (Quick Usage)

لتثبيت أي مهارة داخل بيئة **Claude Code** على جهازك:

```bash
# استنساخ المستودع
git clone https://github.com/moazmaster4/claude-skills-collection.git

# نسخ المهارات الجديدة المدمجة إلى مجلد مهارات كلود كود
cp -r claude-skills-collection/new-skills/consolidated/* ~/.claude/skills/

# أو نسخ مهارة محددة فقط
cp -r claude-skills-collection/new-skills/consolidated/offer-design-pricing ~/.claude/skills/
```

---

## 🛡️ ملاحظات السلامة والنزاهة (Integrity Notes)

- تمت مراجعة المستودع بالكامل آلياً للتأكد من خلوه من المفاتيح السرية الحقيقية (Real API Keys/Tokens) والملفات الثنائية المؤقتة (`__pycache__`, `*.pyc`).
- تم الحفاظ على المهارات الشقيقة في نفس المستويات النسبية داخل كل مجموعة لضمان عمل الروابط الداخلية (`../sibling/SKILL.md` و `../../delegate-setup/scripts/lane.mjs` و `../INDEX.md`) بصورة سليمة.
