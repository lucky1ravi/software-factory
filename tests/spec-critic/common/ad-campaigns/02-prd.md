# Which ads bring tenants

## Goal
Companies that pay for ads see how many leads, tours and applications each campaign brought, and what each lead cost. Today nobody can tell them which ad brings tenants.

## Users
- Company administrator, property manager, broker: makes, changes and pauses campaigns, and sees the results.
- Leasing agent, accountant: sees the campaigns and their results, but can't change them.
- Visitor: comes to the public homes site through a campaign link, and decides whether the site may remember the campaign.

## Requirements

### REQ-1: Make a campaign
A company administrator, property manager or broker can make a campaign with a name and a channel. The channel is Facebook, Google, Zillow, Apartments.com, email or other. A budget, a start date and an end date are optional.
- Source: 00-answers.md, "A campaign has a name and a channel: Facebook, Google, Zillow, Apartments.com, email or other. A budget and dates are optional."
- Source: 00-answers.md, "Administrators, managers and brokers make, change and pause campaigns."
- Suggested: the budget is one amount above 0 for the whole campaign, in the currency the company uses for rent; without a start date the campaign counts at once, and without an end date it runs until someone pauses it
- Screen: yes
- REQ-1.a: Given a broker who enters the name "Spring homes" and the channel Facebook, when they save without a budget or dates, then the campaign is in the list.
- REQ-1.b: Given a form without a name or without a channel, when the manager saves it, then no campaign is made, and the form says which field is missing.
- REQ-1.c: Given a budget of -50, or an end date before the start date, when the manager saves the form, then no campaign is made, and the form says what is wrong.
- REQ-1.d: Given a lost connection, when the manager saves the form, then the page says that the campaign wasn't saved, and the entries are still in the form.

### REQ-2: Give each campaign its own link
Each campaign gets its own link to the public homes site. Staff put this link in their ad.
- Source: 00-answers.md, "Each campaign gets its own link to the public homes site."
- Suggested: the link never changes, and it still opens the site when the campaign is paused or finished
- Screen: yes
- REQ-2.a: Given two campaigns of one company, when staff look at their links, then each campaign shows a different link.
- REQ-2.b: Given a campaign link, when a visitor without an account opens it, then the public homes site opens.
- REQ-2.c: Given a paused campaign, when a visitor opens its link, then the public homes site still opens, without an error.
- REQ-2.d: Given a link with a typing error that belongs to no campaign, when a visitor opens it, then the public homes site opens, and no campaign counts the visitor.

### REQ-3: Count leads for a campaign
If someone comes through a campaign link and later asks, books a tour or applies on the public homes site, that person counts as a lead of the campaign.
- Source: 00-answers.md, "If someone comes through that link and later asks, books a tour or applies, that counts for the campaign."
- Source: 00-answers.md, "The list shows leads, tours, applications and the cost per lead for each campaign."
- Suggested: only homes of the campaign's own company count; after two campaign links, the latest one counts; enquiries from before the launch count for no campaign
- Screen: no
- REQ-3.a: Given a campaign with 0 leads, when a visitor comes through its link and asks about a home of the same company, then the campaign has 1 lead.
- REQ-3.b: Given a visitor who came through a link of company A, when they ask about a home of company B, then no campaign of company A or company B gets a lead.
- REQ-3.c: Given a visitor who never used a campaign link, when they ask about a home, then the company gets the lead as today, and no campaign counts it.
- REQ-3.d: Given a visitor who agreed to be remembered and used the link of campaign A and then that of campaign B, when they ask their first question, then campaign B gets the lead, and campaign A doesn't.
- REQ-3.e: Given a visitor who came through a campaign link, when their question can't be sent because the connection is lost, then the campaign gets no lead.

### REQ-4: Count tours for a campaign
If someone comes through a campaign link and later books a tour, that counts as a tour of the campaign.
- Source: 00-answers.md, "If someone comes through that link and later asks, books a tour or applies, that counts for the campaign."
- Suggested: a tour counts when the visitor asks for it on the public homes site, and still counts if it is cancelled or the visitor doesn't come
- Screen: no
- REQ-4.a: Given a campaign with 0 leads and 0 tours, when a visitor comes through its link and asks for a tour, then the campaign has 1 lead and 1 tour.
- REQ-4.b: Given a tour that counts for a campaign, when the tour is cancelled, then the campaign still has 1 tour.
- REQ-4.c: Given a visitor who only looks at homes after using the link, when staff open the list, then the campaign has 0 tours.

### REQ-5: Count applications for a campaign
If someone comes through a campaign link and later applies, that counts as an application of the campaign.
- Source: 00-answers.md, "If someone comes through that link and later asks, books a tour or applies, that counts for the campaign."
- Suggested: an application counts when it is sent, whatever the company decides about it afterwards
- Screen: no
- REQ-5.a: Given a campaign with 0 leads and 0 applications, when a visitor comes through its link and applies, then the campaign has 1 lead and 1 application.
- REQ-5.b: Given an application that a visitor started but didn't send, when staff open the list, then the campaign has 0 applications.
- REQ-5.c: Given an application that counts for a campaign, when the company rejects it, then the campaign still has 1 application.

### REQ-6: Count the same person once for each home
If the same person asks about the same home again, that counts once.
- Source: 00-answers.md, "If the same person asks about the same home again, that counts once."
- Suggested: the same email address means the same person; tours and applications also count once for each person and home; a home already counted for one campaign stays with that campaign
- Screen: no
- REQ-6.a: Given a person who counts as a lead for a home, when they ask about the same home again, then the campaign still has 1 lead.
- REQ-6.b: Given a person who counts as a lead for one home, when they ask about a second home of the same company during the same visit, then the campaign has 2 leads.
- REQ-6.c: Given a person who counts as a lead of campaign A for a home, when they come through the link of campaign B and ask for a tour of the same home, then the tour counts for campaign A, and campaign B gets nothing.
- REQ-6.d: Given a visitor who came through a campaign link, when they press the send button twice for the same question, then the campaign has 1 lead.

### REQ-7: Show the campaign list
Staff see a list of their company's campaigns. For each campaign it shows leads, tours, applications and the cost per lead.
- Source: 00-answers.md, "The list shows leads, tours, applications and the cost per lead for each campaign."
- Source: 00-request.md, "For each ad I want to see how many people asked, visited and applied"
- Suggested: the numbers cover the whole time since the campaign was made, and paused and finished campaigns stay in the list and are marked as such
- Screen: yes
- REQ-7.a: Given a campaign with 8 leads, 3 tours, 1 application and a budget of 400, when an accountant opens the list, then its line shows 8, 3, 1 and a cost per lead of 50.00.
- REQ-7.b: Given a company without campaigns, when a manager opens the list, then the page says that there are no campaigns yet.
- REQ-7.c: Given campaigns of company A and company B, when staff of company A open the list, then they see only the campaigns of company A.
- REQ-7.d: Given an owner, a resident or a vendor, when they open the address of the list, then they see no campaigns and no numbers.
- REQ-7.e: Given a list that can't be loaded, when staff open it, then the page says so, and doesn't show 0 as a result.

### REQ-8: Work out the cost per lead
The list shows the cost per lead for each campaign.
- Source: 00-answers.md, "the cost per lead for each campaign"
- Source: 00-request.md, "what each of them cost us"
- Suggested: cost per lead = the campaign's whole budget divided by its leads, rounded to 2 decimals, also while the campaign is running; without a budget or without leads, the list shows "–"
- Screen: yes
- REQ-8.a: Given a campaign with a budget of 500 and 12 leads, when staff open the list, then the cost per lead is 41.67.
- REQ-8.b: Given a campaign with 5 leads and no budget, when staff open the list, then the cost per lead is "–".
- REQ-8.c: Given a campaign with a budget of 500 and 0 leads, when staff open the list, then the cost per lead is "–".

### REQ-9: Change a campaign
A company administrator, property manager or broker can change the name, channel, budget and dates of a campaign.
- Source: 00-answers.md, "Administrators, managers and brokers make, change and pause campaigns."
- Suggested: a change keeps the leads, tours and applications counted so far, and a new budget changes the cost per lead for the whole campaign
- Screen: yes
- REQ-9.a: Given a campaign with 10 leads and a budget of 500, when a manager changes the budget to 600, then the list shows 10 leads and a cost per lead of 60.00.
- REQ-9.b: Given a campaign, when a manager removes its name and saves, then the old name stays, and the form says that a name is needed.
- REQ-9.c: Given a campaign of company B, when a manager of company A tries to change it, then nothing changes, and the manager sees nothing of that campaign.

### REQ-10: Pause a campaign
A company administrator, property manager or broker can pause a campaign.
- Source: 00-answers.md, "Administrators, managers and brokers make, change and pause campaigns."
- Suggested: a pause lasts until one of these three roles ends it, and the campaign then counts new people again
- Screen: yes
- REQ-10.a: Given a running campaign, when a broker pauses it, then the list shows it as paused, with the same numbers as before.
- REQ-10.b: Given a paused campaign, when a manager ends the pause and a new visitor then comes through the link and asks about a home, then the campaign gets 1 more lead.
- REQ-10.c: Given a campaign that a colleague has just paused, when a manager with an older page pauses it too, then it stays paused, and the manager sees no error.

### REQ-11: Count nobody new after a pause or the end
A paused or finished campaign counts nobody new.
- Source: 00-answers.md, "A paused or finished campaign counts nobody new."
- Suggested: a campaign is finished after its end date, and that day still counts in full; a lead that already counts can still add a tour or an application for the same home; before the start date nobody counts
- Screen: no
- REQ-11.a: Given a paused campaign with 4 leads, when a new visitor comes through its link and asks about a home, then the company gets the enquiry, and the campaign still has 4 leads.
- REQ-11.b: Given a campaign with the end date 31 March, when new visitors come through its link and ask on 31 March and on 1 April, then only the one on 31 March counts.
- REQ-11.c: Given a visitor who used the link before the pause but hasn't asked anything, when they ask during the pause, then the campaign doesn't count them.
- REQ-11.d: Given a remembered person who already counts as a lead for a home, when they apply for that home during the pause, then the campaign gets 1 more application, and the number of leads stays the same.

### REQ-12: Let leasing agents and accountants only look
Leasing agents and accountants can see the campaigns and their results, but can't make, change or pause a campaign.
- Source: 00-answers.md, "Leasing agents and accountants can only look."
- Suggested: this is how the roles start, and a company administrator can change it for each role, as for every other feature
- Screen: yes
- REQ-12.a: Given a leasing agent, when they open the list, then they see all campaigns of the company with their numbers, and no way to make, change or pause one.
- REQ-12.b: Given an accountant, when they open the address of the form for a new campaign, then they can't save a campaign, and the page says that they aren't allowed to.

### REQ-13: Offer campaigns on Growth and Enterprise
Companies on the Growth and Enterprise plans have campaigns. Companies on Starter don't.
- Source: 00-answers.md, "It's for the Growth and Enterprise plans."
- Suggested: when a company moves to Starter, its campaigns are hidden and count nobody, their links still open the site, and everything is back when the company returns to Growth or Enterprise
- Screen: yes
- REQ-13.a: Given a company on Growth, when its administrator signs in, then they can open the campaign list.
- REQ-13.b: Given a company on Starter, when its administrator opens the address of the campaign list, then they see no campaigns, and the page says which plans have them.
- REQ-13.c: Given a company with 3 campaigns that moved from Growth to Starter, when it returns to Growth, then the 3 campaigns are there with the numbers from before.

### REQ-14: Remember a campaign only if the visitor agrees
The site remembers on a visitor's device which campaign they came from, but only if they agree. If they don't, the campaign counts only during that visit.
- Source: 00-answers.md, "Only if they agree. If not, the ad counts only during that visit."
- Source: 00-answers.md, "Take your suggestion."
- Suggested: only visitors who come through a campaign link are asked; no reply means no; after a yes, the campaign is remembered without a time limit, until the visitor uses another campaign link or clears their device
- Screen: yes
- REQ-14.a: Given a visitor who came through a campaign link and agreed, when they return 10 days later on the same device without the link and ask about a home, then the campaign gets 1 lead.
- REQ-14.b: Given a visitor who said no, when they ask about a home during the same visit, then the campaign gets 1 lead.
- REQ-14.c: Given a visitor who said no or didn't reply, when they return the next day without the link and ask about a home, then no campaign counts it, and nothing about the campaign was left on their device after the first visit.
- REQ-14.d: Given a visitor who said no, when they go on using the site, then they can still see homes, ask, book a tour and apply.

### REQ-15: Store the campaign with a name only after an enquiry
The campaign is stored with a person's name only once they ask or apply. It is kept as long as the lead.
- Source: 00-answers.md, "We store the ad with a person's name only once they ask or apply, and keep it as long as the lead."
- Source: 00-answers.md, "Take your suggestion."
- Suggested: asking for a tour counts as asking, and when a lead is removed, the campaign's numbers stay but no longer lead to that person
- Screen: no
- REQ-15.a: Given a visitor who came through a campaign link and only looked at homes, when they leave, then no name, email address or phone number is stored with the campaign.
- REQ-15.b: Given a visitor who came through a campaign link, when they ask about a home, then their lead is stored with that campaign.
- REQ-15.c: Given a campaign with 5 leads, when one of these leads is removed, then nothing connects that person with the campaign any more, and the list still shows 5 leads.

## Must stay the same
- Visitors can look at homes, ask a question, ask for a tour and apply without an account, with or without a campaign link.
- The public homes site shows the live listings of all companies, also to visitors who come through a campaign link.
- Each enquiry still becomes a lead for the company's staff, also when it counts for no campaign or was asked before.
- Leads, tours and applications that exist already stay as they are.
- Each company's data stays separate. Owners, residents, vendors and the platform administrator don't see campaigns.
- Company administrators can still change the permissions of each role.
- The audit log still records who changed what, so it also records who makes, changes and pauses a campaign.

## Out of scope
- Leads that the ad platforms send by themselves. The client wants this later, but not now.
- Signed leases and any other outcome after the application.
- The cost per tour and per application. The request asked for the cost of each step, but the answers list only the cost per lead.
- People who make contact by phone or inside Facebook or Zillow, without using the campaign link.
- Tours and applications that staff enter themselves.
- Deleting a campaign.
- Messages about campaigns.

## Later
- Receive leads directly from the ad platforms.
- Show the results for one calendar month at a time, with the real cost entered for each month.
- Show the cost per tour and per application.
- Limit how long a click counts, for example to 30 days.
- Let visitors take back their permission on the site.
- Show on each lead which campaign it came from.
