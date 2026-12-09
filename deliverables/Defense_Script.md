# Seven-minute defense script

**Target:** 7 minutes total, with a 4-minute live demonstration. The spoken script is in English to match the project materials. Keep demo credentials private; the local password is stored in `.env` as `DEMO_PASSWORD`.

## 0:00–0:25 | Slide 1 — Team and project

“Good morning. We are presenting the KBTU Library Loan Renewal Service. Our team is Razyyev Ibrakhim, project manager and business analyst; Uralbayev Almat, system analyst and architect; Yeerhanati Bahetikailaide, backend and database developer; Tilektes Ismail, frontend and BI developer; and Tileuzhan Ayala, AI and implementation specialist. We built a working prototype for readers and library staff.”

## 0:25–1:05 | Slide 2 — Business need

“The service focuses on one library task: renewing a borrowed book. When requests and decisions are handled through fragmented channels, it is harder for readers to follow a request and for staff to track the queue. Our proposed service gives the reader a request history and gives the librarian one prioritized queue. We have not measured current KBTU service times, so we present this as a prototype and a process proposal, not a measured improvement.”

## 1:05–1:40 | Slide 3 — Process redesign

“Our AS-IS model describes the team's understanding of the current process and should be confirmed with library staff. In the TO-BE flow, the reader signs in, chooses an open loan, and sends a request. The API checks ownership and eligibility, prevents a duplicate pending request, and places valid work in the staff queue. A librarian approves with a later due date or declines with a reason. The system records the decision and notifies the reader.”

## 1:40–2:10 | Slide 4 — System design

“The frontend has separate reader and librarian workspaces and a BI dashboard for analysts. The Django REST API uses JWT authentication and role-based permissions. PostgreSQL stores six core entities, including loans, requests, decision logs and notifications. A transaction keeps the loan update and decision record together. The AI notebook is a separate proof of concept; it does not make decisions in the live service.”

## 2:10–6:10 | Slide 5 — Four-minute live demonstration

### 2:10–3:00 | Reader workspace

“First, I sign in as a reader. This screen lists only this reader's open loans, their due dates and renewal counts. I choose an open loan with no pending request and send a renewal request. The request now appears in the reader's history with pending status.”

### 3:00–4:00 | Librarian workspace

“Now I sign in as the librarian. The queue is ordered by loan due date and then request time. I review the request and approve it with a later due date. The same screen can decline a request with a reason. The system saves the decision and creates an in-app notification.”

### 4:00–4:40 | Reader outcome

“I return to the reader account. The request history now shows the decision, and the notification appears here. The reader can mark it as read. These are live API-backed screens, and the API enforces the user's role and ownership.”

### 4:40–5:40 | BI dashboard

“Here are the six dashboard measures: total renewal requests, pending requests, approval rate, average decision time, overdue loans, and at-risk loans due within seven days. They come from the analytics API. The records are synthetic, and date-based counts use the Asia/Almaty date.”

### 5:40–6:10 | Database evidence

“The demo seed contains 120 books, 120 loans and 90 renewal requests, with 30 requests in each status before this live transaction. We also ran six SQL queries against PostgreSQL. The seed and SQL results are included in the repository.”

## 6:10–6:40 | Slide 6 — AI proof of concept

“Our separate notebook evaluates logistic regression on 1,000 synthetic rows, with 750 for training and 250 for holdout. ROC-AUC is 0.698, and accuracy is 0.636 compared with 0.616 for the majority baseline. These figures describe only synthetic data. The model is not connected to the service, and a librarian remains responsible for every decision.”

## 6:40–7:00 | Slide 7 — Recommendation

“Our next step is a supervised shadow pilot after library policy, privacy and data access are confirmed. The estimate of about 68 staff hours saved is an illustrative scenario based on assumptions, not a measured benefit. Thank you.”

## Demo recovery

- If sign-in fails, show the service URL and Swagger contract, then move on without claiming the transaction succeeded.
- If the selected loan already has a pending request, choose another eligible open loan.
- If the live demo is interrupted, show the seeded status counts and the recorded 12-test result. State clearly which actions were not demonstrated live.

## Likely questions

1. **What does the prototype implement?** Reader loan/request/history/notification screens, librarian queue and decisions, and an analyst dashboard, backed by role-protected APIs.
2. **How are duplicate requests prevented?** The service checks under a loan lock and PostgreSQL enforces one pending request per loan with a partial unique constraint.
3. **What does the database contain?** The demo seed has 120 loans, 120 books and 90 renewal requests, plus users, decision logs and notifications. The records are synthetic.
4. **What are the dashboard measures?** Six documented measures from the summary API: total, pending, approval rate, average decision time, overdue open loans and loans due within seven days.
5. **Are the AI metrics real library outcomes?** No. They are holdout results on generated synthetic data. The model is a separate PoC.
6. **What remains before deployment?** Confirm current process and policy with library staff, complete browser and keyboard acceptance checks, review privacy/security, and evaluate approved real data in a human-supervised pilot.
