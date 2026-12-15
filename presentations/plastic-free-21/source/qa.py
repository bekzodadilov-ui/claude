# Builds the Q&A preparation sheet (.docx). All answers are based on GROUPPROJECTSUST.docx;
# anything the report does not cover is marked with ⚠ so the team can agree on it beforehand.
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_BREAK

out = sys.argv[1] if len(sys.argv) > 1 else 'Plastic-Free-21_QA-Prep.docx'
DARK, OLIVE, GREY, TERRA = RGBColor(0x2A, 0x41, 0x27), RGBColor(0x5E, 0x66, 0x30), RGBColor(0x6B, 0x6B, 0x6B), RGBColor(0xB5, 0x4E, 0x2C)

# (likely, question EN, question RU, answer EN, note RU or None, needs_team_decision)
POOL = [
("Bekzodjon Kirgizbayev — the project in general", [
 (True, "Can you summarise your project in one or two sentences?", "Расскажите о проекте в двух предложениях.",
  "Plastic-Free 21 was a Telegram challenge for students at Webster University Tashkent. Each participant gave up one single-use plastic item and reported every evening with a one-tap poll. It ran from 14 to 20 November 2026: 12 people made 59 check-ins and reported skipping 104 items — about 1.2 kg of plastic.", None, False),
 (True, "Was your project successful?", "Был ли проект успешным?",
  "Partly. We achieved one of our three goals — we reported the items avoided and their weight. We did not reach 30 registrations (we had 12), and only 2 of 12 participants checked in every day. But 70.2% of all possible check-ins were made, even during exam preparation, and the project cost almost nothing besides the prize. So the format works, but it needs better timing, promotion and rewards.", None, False),
 (True, "Your introduction says the challenge lasted 21 days, but your results are for 7 days. Which is correct?", "Во введении написано, что челлендж длился 21 день, а результаты за 7 дней. Где правда?",
  "It ran for 7 days, from 14 to 20 November. 21 days was the plan in our outline. Votes fell as participants prepared for final exams, so we ended it after seven days. Table 1 in the report shows this change.",
  "В Introduction репорта действительно написано «lasted for 21 days» — это неточность. Не спорьте: честно скажите, что 21 день — это план, а фактически было 7.", False),
 (False, "Why is it called “Plastic-Free 21”?", "Почему проект называется «Plastic-Free 21»?",
  "Because the challenge was planned for 21 days. “WUT” in the channel name “Plastic-Free 21 | WUT” stands for Webster University Tashkent.", None, False),
 (False, "Who did what in your team, and how did you divide the work?", "Кто что делал в команде и как вы распределили работу?",
  "Bekzodjon was the team leader. Samira researched the problem and found the sources. Yasminabonu prepared and ran the challenge. Diyora kept the check-in records and calculated the results. Miraziz analysed the problems, compared our project with Plastic Free July and looked at the stakeholders. As team leader, I coordinated the team, kept the deadlines and put the report and slides together. Each of us presented our own part today.", "Распределение ролей — из репорта (раздел Project Implementation); что делал руководитель — из вашего файла Plastic-Free_21_QA.", False),
 (False, "What was the timeline of the project?", "Как проект шёл по времени?",
  "We proposed the challenge in October 2026. We launched it on 14 November 2026, ran the daily polls from 14 to 20 November, and published the results on 21 November.", None, False),
]),
("Samira Karimova — the problem and background", [
 (True, "Why did you choose single-use plastic as your topic?", "Почему вы выбрали тему одноразового пластика?",
  "Plastic waste doubled globally between 2000 and 2019, to more than 353 million tonnes, and a large part of it is single-use plastic. Only 9% was recycled and 22% was mismanaged (OECD, 2022). And single-use items are something students use every day, so a small student project could actually change something.", None, False),
 (True, "Why not just recycle more plastic?", "Почему бы просто не перерабатывать больше?",
  "Recycling alone cannot solve the problem: globally only 9% of plastic waste was recycled, and in Uzbekistan only 6.1% of urban waste was processed in 2024. That is why we focused on avoiding plastic in the first place — prevention and reduction, which are the first parts of SDG target 12.5.", None, False),
 (False, "If only 9% was recycled and 22% mismanaged, what happened to the rest?", "Если 9% переработано и 22% плохо утилизировано — куда делось остальное?",
  "Most of the rest went to landfills or was burned. In our report we only used the two numbers for recycling and mismanaged waste.",
  "Не из репорта, для справки: по тому же отчёту OECD (2022) около 50% пластика попадает на полигоны и около 19% сжигается. Если не уверены, цифры не называйте.", False),
 (True, "What is SDG 12.5 and how is it connected to your project?", "Что такое SDG 12.5 и как она связана с проектом?",
  "SDG 12 is about responsible consumption and production. Target 12.5 says that by 2030 we should substantially reduce waste through prevention, reduction, recycling and reuse. Our challenge works on prevention and reduction — participants simply didn't take the plastic item. In our conclusion we say that a bigger version of this format could support SDG 12.5 at our university.", None, False),
 (False, "What is PP-4291?", "Что такое PP-4291?",
  "It is the Presidential resolution of 17 April 2019 that approved Uzbekistan's Strategy for solid household waste management for 2019–2028. It sets the policy direction, but most waste still remains unprocessed — only 6.1% of 14.8 million tonnes of urban waste was processed in 2024.", None, False),
 (False, "Why did you focus on students?", "Почему именно студенты?",
  "Students use coffee cups, takeout containers, bottled water and plastic bags almost every day. Our target audience was students and professors at our university, because they buy drinks and food on campus every day. And honestly, we all do it too.", None, False),
 (True, "Why do you say awareness is not enough?", "Почему вы говорите, что одной осведомлённости мало?",
  "People usually use plastic because of habit and convenience, not because they don't know it is harmful (Heidbreder et al., 2019). Interventions with prompts, feedback and commitment work better than information campaigns. So instead of just informing people, we asked them to make a commitment and gave them a daily prompt.", None, False),
 (False, "Which research did you base your design on?", "На какие исследования вы опирались?",
  "Three studies. Heidbreder et al. (2019): plastic use is driven by habit and convenience. Lokhorst et al. (2013): making a specific commitment increases pro-environmental behaviour — so each person committed to one item. Lally et al. (2010): habits form by repeating a behaviour in a stable context — so we used the same daily cue every evening.", None, False),
 (False, "Where did the idea come from?", "Откуда идея?",
  "From Plastic Free July — a global movement that started in Western Australia in 2011, where people commit to avoiding single-use plastic for one month. We made a small, local version for our university.", None, False),
 (False, "Why Telegram and not Instagram or a website?", "Почему Telegram, а не Instagram или сайт?",
  "Telegram is the main messaging app for students at our university, so nobody had to install or learn anything new. We could run registration, the daily polls and the results post all in one channel and its discussion group.", None, False),
]),
("Yasminabonu Muxamedova — how the challenge worked", [
 (True, "How exactly did the challenge work?", "Как именно работал челлендж?",
  "We created the Telegram channel “Plastic-Free 21 | WUT”. People registered by sending us their name and the one item they chose to give up: paper cups, takeaway containers, plastic bottles or plastic bags. Every evening we posted a one-tap poll: “How many single-use items did you avoid today?” with the options 1 item, 2 items, 3 or more items, and Not today. Participants who checked in every day shared a prize of 400,000 UZS.", None, False),
 (False, "Why only one item and not all plastic?", "Почему только один предмет, а не весь пластик?",
  "A full lifestyle change is hard. A specific commitment works better (Lokhorst et al., 2013), so each person chose just one item. It made the challenge easy to start and easy to report.", None, False),
 (False, "How did people register?", "Как люди регистрировались?",
  "By direct message on Telegram: they sent us their name and their chosen item, or replied “Yes, I'm in” to our personal invitation. The first registrations came within an hour, and 12 people registered in total.", None, False),
 (False, "How did you get 56 subscribers?", "Откуда 56 подписчиков?",
  "Before the launch we invited classmates and friends to the channel directly. The launch post itself had 55 views.", None, False),
 (True, "Why did you post the poll in two places?", "Зачем опрос был в двух местах?",
  "In the channel the vote was anonymous. In the discussion group everyone could see the votes. Because the prize depended on daily check-ins, we needed to know who voted, so we counted only the group votes of the 12 registered participants. Participants were told about this from the first day.", None, False),
 (True, "What changed compared with your original plan?", "Что изменилось по сравнению с планом?",
  "Six things (Table 1). Registration: direct messages instead of a Google Form. Daily check-in: a one-tap poll instead of a Google Form. We added a 400,000 UZS prize. The promotion week was not carried out. Instead of a daily tip, the poll itself was the reminder. And the duration was 7 days instead of 21.", None, False),
 (False, "Why did you drop the Google Form?", "Почему отказались от Google Form?",
  "A form means leaving Telegram and filling in fields every evening. A one-tap poll has fewer steps, and the group votes showed who checked in every day. For registration, direct messages were faster and more personal.", None, False),
 (True, "Why did you add a cash prize? Doesn't money spoil real motivation?", "Зачем денежный приз? Деньги не портят настоящую мотивацию?",
  "We added it to encourage daily check-ins. It's a fair point — Plastic Free July has no prize and relies on personal and social motivation. In our case the prize helped people keep reporting, but the all-or-nothing rule was a weakness: after missing one day there was no reason to continue. Next time we would reward people by the number of days they checked in.", None, False),
 (True, "Why didn't you do the promotion week?", "Почему не было недели продвижения?",
  "We planned one week of promotion in class group chats before the start, but we ran out of time before finals, so we only had the channel post and personal invitations on launch day. This is one of our weaknesses, and it may explain why only 21.4% of subscribers registered.",
  "Причина «не успели до сессии» — из вашего файла Plastic-Free_21_QA; в репорте её нет.", False),
 (True, "Why did you stop after 7 days instead of continuing after the exams?", "Почему остановились через 7 дней, а не продолжили после экзаменов?",
  "It was the week before final exams: the number of votes went down, and we were running out of time in the semester. So we stopped after seven days instead of 21 and reported what we had.",
  "В репорте указана только первая причина (голоса упали); «не хватало времени» — из вашего файла Plastic-Free_21_QA. Называйте обе причины одинаково.", False),
 (False, "How were the winners rewarded?", "Как наградили победителей?",
  "On 21 November we published the results post, and each of the two participants who checked in on all seven days received 200,000 UZS — 400,000 UZS in total.", None, False),
 (False, "Why does your results post say “Nov 14 – Nov 21”?", "Почему в посте с результатами написано «Nov 14 – Nov 21»?",
  "The polls ran from 14 to 20 November; 21 November was the day we announced the results. We explain this in the note under Figure 2.", None, False),
 (True, "How did you protect participants' privacy?", "Как вы защищали приватность участников?",
  "Participants knew from the first day that their votes in the discussion group were visible. On all screenshots, names, profile photos and other personal details are blurred, including the finishers' names. The channel was deleted after the challenge ended.", None, False),
]),
("Diyora Yunusova — results, plastic and budget", [
 (True, "What are your main results?", "Какие основные результаты?",
  "12 people registered — 21.4% of 56 subscribers. 59 of 84 possible check-ins were made — a check-in rate of 70.2%. Participants reported skipping 104 single-use items: 1.76 per check-in and 8.7 per participant. Two participants (16.7%) checked in every day. That is about 1.2 kg of plastic, with a range of 0.01 to 3.1 kg.", None, False),
 (False, "How did you get 84 possible check-ins and 70.2%?", "Откуда 84 возможных отметки и 70.2%?",
  "12 participants × 7 days = 84 possible check-ins. 59 were made, and 59 ÷ 84 = 70.2%.", None, False),
 (True, "If 70.2% of check-ins were made, why did only 2 people check in every day?", "Если отметок 70.2%, почему каждый день отметились только двое?",
  "Many participants missed at least one day — in total, 25 of the 84 possible check-ins were missed. With the all-or-nothing prize, missing even one day meant no reward, so there was no reason to keep going.", None, False),
 (True, "How did you calculate 1.2 kg of plastic?", "Как посчитали 1.2 кг пластика?",
  "We used published masses: 30 g for a polypropylene takeaway container, 9.25 g for a 0.5 L PET bottle, 8.12 g for a lightweight plastic bag and 0.1 g for the plastic lining of a paper cup. The average of the four is (30 + 9.25 + 8.12 + 0.1) ÷ 4 = 11.87 g per item. 104 items × 11.87 g ≈ 1.23 kg.", None, False),
 (True, "Why did you assume an equal mix of items?", "Почему вы предположили равную смесь предметов?",
  "Our poll did not record which item was skipped, and some participants didn't say which item they chose. So an equal mix was the simplest assumption. That's why we also give the full range: 0.01 kg if all items were paper cups and 3.1 kg if all were containers. Next time we would add the item type to the poll.", None, False),
 (False, "Why is a paper cup only 0.1 g of plastic?", "Почему бумажный стакан — это всего 0.1 г пластика?",
  "A paper cup is mostly paperboard. Only the thin polyethylene lining inside is plastic — about 0.1 g, while the whole cup weighs 8.3 g (UNEP, 2021). So if all 104 items were cups, it would be only 0.01 kg of plastic, but about 0.9 kg of paperboard.", None, False),
 (False, "Where do the item masses come from?", "Откуда массы предметов?",
  "From published sources: The Incubation Network (2022) for the container, the International Bottled Water Association (2015) for the bottle, Edwards and Fry (2011) for the bag, and UNEP (2021) for the paper cup.", None, False),
 (False, "Are your mass estimates too high or too low?", "Ваши оценки массы завышены или занижены?",
  "Probably a bit low. We used values at the lower end, and local items are typically heavier — for example, local 0.5 L bottles compared with the US average. So the real amount of plastic may be slightly higher.", None, False),
 (False, "How did you get 5,400 items and 64 kg per year?", "Откуда 5 400 предметов и 64 кг в год?",
  "The whole group skipped 104 items in 7 days — about 15 items per day. Over 365 days that is about 5,400 items, and 5,400 × 11.87 g ≈ 64 kg. It is only an illustration, because the rate actually decreased during the week.", None, False),
 (False, "Is 1.2 kg really significant?", "1.2 кг — это вообще значимо?",
  "In absolute terms, no — it's small. But it came from only 12 people in 7 days, with one item each. The goal was to test whether the format works: people joined quickly and 70.2% of check-ins were made. At the same pace for a year, the group would avoid about 64 kg.", None, False),
 (True, "How do you know participants really avoided the items?", "Откуда вы знаете, что участники действительно отказались от предметов?",
  "We don't know for sure — that's a limitation. The data are self-reported, and because votes were visible in the group, some people may have over-reported. We list this as a weakness. A pre and post survey and item-level questions would make the data stronger.", None, False),
 (False, "What does 1.76 items per check-in mean?", "Что значит 1.76 предмета на отметку?",
  "104 items ÷ 59 check-ins = 1.76. On an average evening, a participant reported skipping almost two items. Per participant it is 104 ÷ 12 = 8.7 items over the week.", None, False),
 (False, "How much did the project cost?", "Сколько стоил проект?",
  "400,000 UZS — only the prize: two finishers × 200,000 UZS. The Telegram channel and group are free, and we made the posts, polls and infographic ourselves. That is about 3,850 UZS per item avoided (400,000 ÷ 104).", None, False),
 (False, "Who paid for the prize?", "Кто оплатил приз?",
  "Our team — the five students. In the stakeholder table, the project team is the stakeholder that funded the prize.", None, False),
 (True, "Did you reach your goals?", "Достигли ли вы целей?",
  "One of three. Goal 1 — at least 30 registrations: not met, we had 12, which is 40% of the target. Goal 2 — most participants check in every day for 21 days: not met, only 2 of 12 did, and only for 7 days. Goal 3 — report the items avoided and their weight: achieved, 104 items and about 1.2 kg.", None, False),
 (False, "Why did only 21.4% of subscribers register?", "Почему зарегистрировались только 21.4% подписчиков?",
  "12 of 56 subscribers registered. We think the main reason is that we skipped the promotion week — people only saw one post and our personal invitations on launch day.", None, False),
 (True, "How did you count the answer “3 or more items”?", "Как вы считали ответ «3 и больше»?",
  "[Agree on the answer with Diyora before the defence.]",
  "В репорте этого нет. Уточните у Диёры, как получилось 104 (расчёты — часть Диёры). Если «3 или больше» считали как 3, так и скажите: «We counted it as 3, so our total is a conservative estimate».", True),
 (False, "Did a “Not today” vote count as a check-in?", "Считался ли ответ «Not today» отметкой?",
  "[Agree on the answer with Diyora before the defence.]",
  "В репорте не сказано. Спросите у Диёры, входят ли голоса «Not today» в 59 отметок.", True),
 (False, "How did the number of votes change from day to day?", "Как менялось число голосов по дням?",
  "We only kept the totals, not a daily breakdown. What we saw is that the number of votes went down during the week, as participants started preparing for final exams.",
  "«Only totals» — из вашего файла Plastic-Free_21_QA. Не называйте цифр по дням.", False),
]),
("Miraziz Mirzafarov — analysis and lessons", [
 (True, "Who are your stakeholders, and why did you place them like that?", "Кто ваши стейкхолдеры и почему они так расположены?",
  "The project team had high influence and high interest: we designed and ran the challenge and funded the prize. Our instructor, Hikoyat Salimova, had high influence and medium interest, as the person who set the requirements and assessed the project. The 12 participants had medium influence and high interest: their check-ins produced all the results. The 56 subscribers had low influence and medium interest: they were potential participants. Campus cafés and participants' friends and families had low influence and low interest, but cafés could sell fewer cups, containers and bottles, and families may copy the new habits.", None, False),
 (False, "Why are campus cafés “low influence”? Couldn't they help?", "Почему кафе — «низкое влияние»? Разве они не могли помочь?",
  "In our project they were indirect stakeholders: they didn't take part, but they could sell fewer cups, containers and bottles. In a bigger version, working with campus cafés could be useful.",
  "Вторая фраза — идея на будущее, в репорте её нет. Можно сказать, но как предложение.", False),
 (True, "How is your project different from Plastic Free July?", "Чем ваш проект отличается от Plastic Free July?",
  "Plastic Free July is huge: about 174 million people in 190 countries in 2025, one month every year. Ours had 12 participants in one channel for 7 days. They let people choose any actions; we asked for one specific item. They rely on personal and social motivation; we used a cash prize. They measure with pledges and surveys; we used a daily one-tap poll. And they give tips, guides and resources; we only had rules and results posts.", None, False),
 (False, "What is better in your project than in Plastic Free July?", "В чём ваш проект лучше Plastic Free July?",
  "Daily measurement. Plastic Free July uses pledges and surveys, while our project checked participants' behaviour every day with a one-tap poll — so we had daily data at almost no cost.", None, False),
 (False, "What can you learn from Plastic Free July?", "Чему можно научиться у Plastic Free July?",
  "To make the challenge longer, choose a better time for it, and give participants more practical tips — while keeping our daily reporting.", None, False),
 (True, "What was your biggest strength?", "Ваша главная сильная сторона?",
  "Even during exam preparation, 70.2% of possible check-ins were made. Putting the poll in the discussion group solved a real measurement problem: we could verify who checked in each day, and participants knew this from the first day. And the project cost almost nothing besides the prize.", None, False),
 (True, "What was your biggest weakness?", "Ваша главная слабая сторона?",
  "The short duration. We ran only 7 days, but Lally et al. (2010) found that forming a new habit took about 66 days, with a range of 18 to 254. The other weaknesses were only 2 finishers because of the all-or-nothing prize, no promotion week, self-reported data and no item-level data.", None, False),
 (False, "Lally found 66 days for a habit. Why did you plan only 21 days?", "Лалли говорит про 66 дней. Почему вы планировали только 21?",
  "Even 21 days is at the short end — Lally et al. found 66 days on average, with a range of 18 to 254. We chose 21 days as a realistic length for students within one semester. We see it as a first step; a longer challenge, like Plastic Free July's full month, would work better.",
  "«Realistic length for students» — из вашего файла Plastic-Free_21_QA; в репорте причина выбора 21 дня не названа.", False),
 (True, "What would you do differently?", "Что бы вы сделали иначе?",
  "Start earlier in the semester, away from final exams. Promote the challenge one week before. Run the full 21 days. Give rewards based on the number of days checked in instead of all-or-nothing. Add the item type to the daily poll. And send reminders, share tips like Plastic Free July does, and run a survey before and after the challenge to see if habits changed.", None, False),
 (False, "How would tiered rewards work?", "Как работали бы награды по уровням?",
  "Instead of one all-or-nothing prize, participants would get rewards depending on how many days they checked in. Then missing one day doesn't make them stop.",
  "Точная схема (сколько за сколько дней) в репорте не описана. Если спросят цифры, скажите, что схему ещё нужно продумать.", False),
 (True, "Did the challenge actually change people's habits?", "Изменил ли челлендж привычки людей?",
  "We can't say — we didn't measure habits before and after, and 7 days is too short for a habit to form. That's exactly why we would add a pre and post survey next time.", None, False),
 (False, "Could this work for the whole university?", "Сработает ли это для всего университета?",
  "We think so, with changes: a week of promotion, better timing, a fairer reward system and item-level data. With these, the same format could support SDG target 12.5 on a larger scale at our university.", None, False),
 (False, "What did you learn from this project?", "Чему вы научились в этом проекте?",
  "Timing and promotion matter more than the idea. A simple format can get people involved quickly and collect daily data almost for free — but timing and reward design matter a lot. Exam week cut our challenge short, and the all-or-nothing prize stopped people after one missed day. We also learned that measurement must be planned in advance — we should have asked for the item type in the poll.",
  "Это вопрос о вашем опыте — можно дополнить своими словами.", False),
]),
("Whole team — critical and methodological questions", [
 (True, "12 people is a very small sample. Can you generalise your results?", "12 человек — очень маленькая выборка. Можно ли обобщать?",
  "No, and we don't claim to. Participants came through our invitations to classmates and friends, so they are not a random sample of the university. Our results show that the format can work, not how much plastic all students would avoid.", None, False),
 (False, "Weren't the results biased because participants were your friends?", "Не искажены ли результаты, раз участники — ваши друзья?",
  "Possibly. Friends may be more willing to join and to report positively, and votes in the group were visible, which may have caused some over-reporting. We list self-reported data as a weakness.", None, False),
 (False, "Is “items avoided” the same as reducing plastic? People might just use more later.", "«Отказался от предмета» — это то же, что сократил пластик? Люди могут потом наверстать.",
  "Not exactly. We measured what people reported not using on each day of the challenge. We don't know what they did afterwards — that's why we would add a survey after the challenge.", None, False),
 (False, "Some participants didn't specify an item. How did you handle that?", "Некоторые не указали предмет. Что вы с этим делали?",
  "We couldn't know which item each person skipped, so the kilogram figure assumes an equal mix of the four items and we give the full range of 0.01 to 3.1 kg.", None, False),
 (False, "Were your participants students or professors?", "Участники были студентами или преподавателями?",
  "Our target audience was both students and professors at our university. [Add the real breakdown if you know it.]",
  "В репорте нет разбивки 12 участников на студентов и преподавателей. Если знаете, скажите честно.", True),
 (False, "Did you, the team, take part in the challenge yourselves?", "А вы сами участвовали в челлендже?",
  "[Agree on the real answer before the defence.]",
  "В репорте этого нет. Договоритесь и отвечайте одинаково.", True),
 (False, "How did you choose the prize amount of 400,000 UZS?", "Как выбрали сумму приза 400 000 сумов?",
  "[Agree on the real answer before the defence.]",
  "В репорте не объяснено. Можно добавить, что это была единственная статья расходов и её оплатила команда.", True),
 (False, "Can you show us the channel or the polls?", "Можете показать канал или опросы?",
  "Unfortunately not — the channel was deleted after the challenge ended. The screenshots in Figures 1 and 2 were taken during the project.",
  "Если спросят, ПОЧЕМУ удалили, причины нет ни в репорте, ни в вашем файле — договоритесь об ответе.", True),
 (False, "Why did you add people to the channel yourselves?", "Зачем вы сами добавляли людей в канал?",
  "It was the fastest way without a promotion week. But joining the challenge was voluntary: only people who replied “Yes, I'm in” were counted as participants.",
  "Из вашего файла Plastic-Free_21_QA; совпадает с репортом.", False),
 (True, "How was the prize paid?", "Как выплатили приз?",
  "In cash: 200,000 UZS to each of the two finishers. We met them on campus on [date]. We have no photos, but we have the messages arranging it, and they can confirm.",
  "Из вашего файла Plastic-Free_21_QA. Обязательно замените [date] реальной датой.", True),
]),
("About the presentation", [
 (True, "Are these photos from your campus or your project?", "Эти фото с вашего кампуса или из проекта?",
  "No. The photos are illustrations from the Open Images Dataset (Flickr), licensed CC BY 2.0 and credited on the References slide. The only real project images are Figures 1 and 2 — our own screenshots, with names and photos blurred.",
  "Важно: не говорите, что на фото ваш университет или ваши участники.", False),
 (False, "What does the chart on the Results slide show?", "Что показывает диаграмма на слайде Results?",
  "It shows the 84 possible check-ins: 59 were made and 25 were missed, so the check-in rate was 70.2%.", None, False),
 (False, "Where can we find your sources?", "Где ваши источники?",
  "On the References slide and at the end of the report — 13 sources in APA style, including the OECD, UNEP, the United Nations and the Plastic Free Foundation.", None, False),
]),
]


NEW = [
 (True, "What was the main lesson of the project?", "Какой главный урок проекта?",
  "Timing and promotion matter more than the idea. We launched right before final exams and skipped the promotion week, which probably cost us sign-ups and cut the challenge to seven days.",
  "Главная мысль — из вашего файла Plastic-Free_21_QA.", False),
 (False, "Why did you choose a challenge and not an awareness campaign?", "Почему челлендж, а не информационная кампания?",
  "Because awareness alone doesn't change behaviour — people use plastic out of habit and convenience (Heidbreder et al., 2019). A challenge adds what works better: a specific commitment and a daily prompt. That's why each participant chose one item and answered a poll every evening.", None, False),
 (False, "What was the hardest part of the project?", "Что было самым сложным в проекте?",
  "Timing. The challenge ran in the week before final exams, the number of votes went down, and we had to end it after 7 days instead of 21. That's why our first improvement is to start earlier in the semester.",
  "Можно дополнить своим опытом.", False),
 (False, "Isn't the 2019 data too old?", "Данные за 2019 год не устарели?",
  "They come from the OECD Global Plastics Outlook, published in 2022 — a major global source, and its global figures go up to 2019. For Uzbekistan we used newer data: 14.8 million tonnes of urban waste in 2024, published by the National Committee on Ecology and Climate Change in 2025.",
  "То, что глобальные цифры OECD заканчиваются 2019 годом, — особенность источника; в самом репорте это не обсуждается.", False),
 (False, "What does “mismanaged” waste mean?", "Что значит «mismanaged» (неправильно утилизированные) отходы?",
  "Waste that is not collected or treated properly — for example, dumped or burned in the open, or leaking into nature.",
  "Определения в репорте нет; это общее значение термина у OECD.", False),
 (False, "Where does the figure of 14.8 million tonnes come from?", "Откуда цифра 14.8 млн тонн?",
  "From the National Committee on Ecology and Climate Change of the Republic of Uzbekistan (2025): 14.8 million tonnes of urban waste were produced in 2024, and only 6.1% of it was processed.", None, False),
 (False, "Why did you choose these four items?", "Почему именно эти четыре предмета?",
  "Because these are the single-use items students use almost every day: coffee cups, takeout containers, bottled water and plastic bags.", None, False),
 (False, "Which weakness would you fix first?", "Какую слабость вы бы исправили первой?",
  "Timing and duration: start earlier in the semester and run the full 21 days. The exam week is what cut our challenge short and reduced the votes.",
  "Это вывод из репорта, а не прямая цитата.", False),
]

ALL = {q[1]: q for _, qs in POOL for q in qs}
ALL.update({q[1]: q for q in NEW})
def pick(*prefixes):
    out = []
    for pr in prefixes:
        m = [k for k in ALL if k.startswith(pr)]
        assert len(m) == 1, (pr, m)
        out.append(ALL.pop(m[0]))
    return out

ROLES = [
 ("Bekzodjon Kirgizbayev — team leader (slides 1–3)",
  "Роль: руководитель команды. Спросят про проект в целом, итоги, сроки, команду и саму презентацию.",
  pick("Can you summarise", "Was your project successful", "Your introduction says", "Why is it called", "Who did what",
       "What was the timeline", "What was the main lesson", "Why did you choose a challenge", "What was the hardest", "Did you, the team",
       "Are these photos")),
 ("Samira Karimova — problem research and sources (slides 4–7)",
  "Роль: исследование проблемы и источники. Спросят про статистику, Узбекистан, SDG 12.5, исследования и источники.",
  pick("Why did you choose single-use", "Why not just recycle", "If only 9%", "What does “mismanaged”", "Isn't the 2019",
       "Where does the figure", "What is SDG 12.5", "What is PP-4291", "Why did you focus on students", "Why did you choose these four",
       "Why do you say awareness", "Which research", "Where did the idea", "Why Telegram", "Where can we find")),
 ("Yasminabonu Muxamedova — prepared and ran the challenge (slides 8–11)",
  "Роль: подготовка и проведение челленджа. Спросят, как всё было устроено, про регистрацию, опросы, приз, изменения плана и приватность.",
  pick("How exactly did", "Why only one item", "How did people register", "How did you get 56", "Why did you post the poll",
       "What changed compared", "Why did you drop", "Why did you add a cash", "How did you choose the prize", "Why didn't you do the promotion",
       "Why did you add people", "Why did you stop after", "How were the winners", "How was the prize paid", "Why does your results post",
       "How did you protect", "Can you show us",
       "Were your participants students")),
 ("Diyora Yunusova — check-in records and results (slides 12–16)",
  "Роль: учёт отметок и расчёт результатов. Спросят про цифры, проценты, расчёт килограммов, бюджет и цели.",
  pick("What are your main results", "How did you get 84", "If 70.2%", "What does the chart", "What does 1.76", "How did you calculate 1.2",
       "Why did you assume", "Some participants didn't", "Why is a paper cup", "Where do the item masses", "Are your mass estimates",
       "How did you get 5,400", "Is 1.2 kg", "How do you know participants", "Is “items avoided”", "How much did the project", "Who paid",
       "Did you reach your goals", "Why did only 21.4%", "How did you count", "Did a “Not today”", "How did the number of votes")),
 ("Miraziz Mirzafarov — analysis, Plastic Free July, stakeholders (slides 17–22)",
  "Роль: анализ проблем, сравнение с Plastic Free July, стейкхолдеры. Спросят про анализ, сильные и слабые стороны, выборку и что бы вы изменили.",
  pick("Who are your stakeholders", "Why are campus cafés", "How is your project different", "What is better in your", "What can you learn",
       "What was your biggest strength", "What was your biggest weakness", "Which weakness would", "Lally found", "12 people is",
       "Weren't the results biased", "What would you do differently", "How would tiered", "Did the challenge actually", "Could this work",
       "What did you learn")),
]
assert not ALL, list(ALL)
SECTIONS = [(h, qs) for h, _, qs in ROLES]
ROLE_RU = {h: r for h, r, _ in ROLES}
SELF = {  # "what exactly did you do?" — wording from the team's own Q&A file
 'Bekzodjon': "I was the team leader. I coordinated the team, kept deadlines and put the report and slides together.",
 'Samira': "I researched the problem and found our sources: global and Uzbek plastic data and the research on behaviour change.",
 'Yasminabonu': "I prepared and ran the challenge: the channel, the launch post, the invitations, the daily polls and the results post.",
 'Diyora': "I kept the check-in records and calculated the results, the plastic weight and the budget.",
 'Miraziz': "I did the analysis: stakeholders, the Plastic Free July comparison, strengths, weaknesses and what we would change.",
}

doc = Document()
st = doc.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(11)
for nm in ('Title', 'Heading 1'):
    doc.styles[nm].font.color.rgb = DARK
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(1.8)
doc.add_heading('Plastic-Free 21 — вопросы и ответы к защите', 0)

def para(text, size=11, color=None, bold=False, italic=False, after=2, before=0, style=None):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after); p.paragraph_format.space_before = Pt(before)
    r = p.add_run(text); r.font.size = Pt(size); r.bold = bold; r.italic = italic
    if color: r.font.color.rgb = color
    return p

total = sum(len(q) for _, q in SECTIONS)
para(f'{total} вопросов, которые могут задать по репорту и презентации. Ответы — по тексту репорта GROUPPROJECTSUST.docx и вашему файлу Plastic-Free_21_QA '
     '(такие места отмечены в примечаниях), на простом английском, их можно говорить как есть. Вопросы разделены по ролям: у каждого из пятерых свой блок — '
     'вопросы, которые скорее всего зададут именно ему, по его части репорта и слайдам.', after=6)
para('★ — самые вероятные вопросы, их стоит выучить в первую очередь.', after=1)
para('⚠ — в репорте нет ответа. Договоритесь в команде заранее и отвечайте одинаково. Не придумывайте фактов.', after=8)

doc.add_heading('Как отвечать', 1)
for t in ['Коротко: 2–4 предложения, потом остановитесь. Если нужно, спросят ещё.',
          'Если вопрос не по вашей части, передайте: «Diyora calculated this — Diyora, can you answer?»',
          "Если не знаете, лучше честно: «We didn't measure that — that's one of the improvements we suggest.»",
          'Про слабые стороны говорите спокойно: вы их сами назвали в репорте, и это плюс, а не минус.',
          'Числа называйте точно как в репорте: 12, 59 из 84 (70.2%), 104 предмета, ≈1.2 кг, 400 000 сумов, 7 дней (план — 21).']:
    para(t, style='List Bullet', after=1)

doc.add_heading('⚠ Договоритесь до защиты', 1)
para('На эти вопросы в репорте нет ответа. Решите заранее, что отвечаете (только правду):', after=3)
for head, qs in SECTIONS:
    for likely, q, ru, a, note, team in qs:
        if team:
            para(f'{head.split()[0]}: {ru}', style='List Bullet', after=1)

n = 0
for head, qs in SECTIONS:
    doc.add_page_break()  # each presenter starts on a new page, so it can be printed separately
    h = doc.add_heading(head, 1)
    para(ROLE_RU[head], size=10, color=OLIVE, italic=True, after=3)
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(4)
    r = sp.add_run('Если спросят, что именно вы делали: '); r.bold = True; r.font.size = Pt(10.5); r.font.color.rgb = DARK
    r = sp.add_run('“' + SELF[head.split()[0]] + '”'); r.italic = True; r.font.size = Pt(10.5)
    for likely, q, ru, a, note, team in qs:
        n += 1
        p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(9); p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(f'{n}. ' + ('★ ' if likely else '') + ('⚠ ' if team else '') + q)
        r.bold = True; r.font.size = Pt(12); r.font.color.rgb = DARK
        rp = para(ru, size=10, color=GREY, italic=True, after=2); rp.paragraph_format.keep_with_next = True
        ap = doc.add_paragraph(); ap.paragraph_format.space_after = Pt(2)
        ap.paragraph_format.keep_together = True
        if note: ap.paragraph_format.keep_with_next = True  # don't strand the note on the next page
        lab = ap.add_run('Answer: '); lab.bold = True; lab.font.color.rgb = OLIVE
        ap.add_run(a)
        if note:
            para('Примечание: ' + note, size=10, color=TERRA if team else OLIVE, italic=True, after=2)
doc.save(out)
print('wrote', out, n, 'questions')
