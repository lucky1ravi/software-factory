# What every product has

Status: the factory's owner reviewed it on 31 December 2026. The points S-61 to S-71 were written from that review, and S-72 to S-74 after the owner's second look on the same day. S-75 to S-86 are what the owner chose on 1 January 2027 from fourteen suggestions, and S-29 and S-49 got wider then. No lawyer or accountant has read the points about law and tax.

Nobody asks for these things, and everybody misses them when they aren't there. So they are settled for each product, before anything is built. `screens.md` says how screens are built, `situations.md` what happens when something goes otherwise, and the packs what the law or a trade asks for. What stands there isn't repeated here.

## How a point is settled

Each point has a number, such as S-12. A number never changes and is never used again, so a new point has a high number wherever it stands. Each point is one of three kinds:

- **Always:** it goes in by itself, because without it the product isn't safe or doesn't work properly.
- **Offered:** many people expect it, but not everybody needs it. The person ticks what they want, in one question for each area. No answer means "Later".
- **Asked:** it costs money, needs more personal data, sends messages or touches the law. The person decides each one, with a suggestion.

A point counts only for the products named beside it:

| Word | The product | Always with |
| --- | --- | --- |
| every | whatever it is | |
| accounts | people sign in | |
| company | is for the people of the person's own company, who work in it together | accounts |
| customers | serves several customer companies | accounts |
| public | is open to everybody who wants to join | accounts |
| sells | takes money | |
| messages | sends email, SMS or the like | |
| files | takes files from people | |
| services | uses services of others | |

One word of a point is enough for it to count. Some words bring another along: whoever works for a company, or joins by themselves, signs in. So such a product has accounts too, and nobody has to remember that.

When a point doesn't count, one line says why ("No accounts: one person, on one device").

When things disagree: the law and safety are raised, and never decided without a word. Then come the person's own words, the contract, the app as it is today, and this page last. A person may take out a point of the kind "always". It then stays visible until the sign-off, with their name.

## 1. Who it is for

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-1 | asked | every | Who uses it: one person, your own company, several customer companies, or everybody? Does it take money? This is asked first, because it decides which points count and is expensive to change later | The answer stands at the top of the requirements |
| S-2 | always | customers | Each company sees only its own people, data and settings, as if the product were made for it alone. That counts for files, search, saved lists, messages, work in the background, copies and logs too | Every call is tried with an account of another company, and each of these places is looked at |
| S-3 | always | customers | The owner adds, blocks and closes a company and invites its first admin, without a developer | Clicked through |
| S-4 | always | customers | A company can connect its own login, once it has proved that the email domain is its own. When that login is broken, an admin still gets in | Clicked through with a test login, and with a domain that isn't theirs |
| S-5 | always | customers | Our own people see a customer's data only with its yes, for a limited time, and the customer can read when it happened | A test without a yes, and after its end |
| S-6 | always | customers | A company that leaves gets all its data. It can be deleted or restored without touching another | Done with two companies side by side |
| S-7 | always | customers | A rush at one company doesn't hold up the others | A load test with one very large company |
| S-8 | asked | customers | May one person belong to several companies? | Clicked through |
| S-9 | asked | customers | What does a company pay for: each person, what it uses, or a plan? What happens when it reaches a limit? | Tests at the limit, and one bill compared by hand |
| S-10 | offered | customers | People come, change and go by themselves with the customer's own list of people | A test with a made-up list |
| S-11 | always | customers | Each company sets its own logo, roles, languages, and which parts it uses | Clicked through, and every call is tried with such a role |
| S-85 | offered | customers | Each company gets a second place to try things out, with made-up data, that touches nothing real | A change in the place for trying shows nowhere in the real one |
| S-86 | asked | customers | Do customers ask for a proof of how safely it is run, such as ISO 27001 or SOC 2? | The list of what that proof asks for, each line with where the product meets it |

## 2. Accounts

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-12 | asked | accounts | Who may join: only by invitation, or everybody by themselves? | Clicked through |
| S-13 | always | accounts | A forgotten password is replaced through a link that works once and for a short time. For an unknown address the answer is the same | Tests, also with an old link |
| S-72 | always | accounts | Nobody gets in by guessing: after a few wrong tries in a row, signing in to that account waits for a while. That counts for the password, for the second step and for its codes | Tests: the try after the limit is refused even when it is right, and after the wait it works again |
| S-14 | always | accounts | Whoever looks after the product needs a second step to sign in. All others can switch it on | Clicked through |
| S-15 | always | accounts | A lost phone locks nobody out: there are codes for that, or an admin helps | Clicked through |
| S-16 | always | accounts | People are told when their password, email address, phone or bank data were changed, also at the old address | Tests of each message |
| S-17 | always | accounts | People can change their email address. The new one counts once it is confirmed | Clicked through |
| S-18 | always | accounts | An account can be closed. Before that it says what goes, what stays, and why | Clicked through, and a look into the database afterwards |
| S-19 | always | public | An email address is confirmed before anything from it reaches others | A test with an address that isn't confirmed |
| S-20 | offered | public | Sign in with Google, Microsoft or Apple | Clicked through with test accounts |
| S-75 | always | accounts | People see where they are signed in, and can end each of these sign-ins. A changed password ends all the others | Signed in on two devices: one ends the other, and a new password ends both |
| S-76 | always | every | What anybody can send without signing in, such as a contact form, can't be flooded: one sender gets only a set number through in a set time, and a program that fills it in is stopped, for example by a captcha | A program sends the form a hundred times: only the set number arrives |
| S-77 | offered | company | People sign in with the login of their own company, such as Microsoft or Google. Whoever leaves the company can't sign in any more | Clicked through with a test login, and with a person who was removed there |
| S-78 | always | public, customers, sells | Whoever joins or buys accepts the terms first. When the terms change, people are asked again. The product keeps who accepted which text and when (An expert has to confirm this) | Clicked through, also after a change of the terms, and a look at what was kept |

## 3. Who may do what

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-21 | always | accounts | The product lists its features. Each one has its permissions: what can be done with it, such as see, add, change, delete and approve | The list is compared with the product: no action is missing from it |
| S-61 | always | accounts | A role is made by ticking permissions in that list. Whoever is in charge makes, changes and removes roles in the product itself. It starts with the roles that it needs | A new role is ticked together and tried: it can do exactly that, and nothing else |
| S-62 | always | accounts | People can be put into groups. A role is given to a person or to a group, and a person can have more than one role: their own and those of their groups. All of them together say what the person may do | Tried with a person who has one role directly and another through a group |
| S-63 | always | accounts | People get permissions through roles only: nobody gets one alone. The code asks for a permission, never for a person or for the name of a role | Every call is tried with a role that lacks its permission, and without any role: all are refused |
| S-64 | always | accounts | A change to a role or a group counts at once for everybody who has it | A permission is taken from a role while somebody with it is signed in: their next click is refused |
| S-22 | always | accounts | There is always somebody in charge. The last admin can't be removed, and can't lock themselves out | Tests |
| S-23 | always | company, customers | When somebody leaves, their open work goes to somebody else | Clicked through |
| S-24 | offered | company, customers | Somebody stands in for a person who is away, for approvals too | Clicked through |
| S-79 | offered | company, customers | What matters most can need a second person, such as a payout or deleting a lot at once. It has two steps with a permission each: one prepares it, another approves it. Whoever is in charge makes a role for each, such as maker and checker, and so decides who needs one. Nothing else is built for it | Tried with a role that only prepares: it waits. Somebody whose role approves says yes: it happens, and the history names both |

## 4. For whoever is in charge

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-25 | always | accounts | Everything that changes in daily work, such as people, texts, prices and settings, is changed in the product. Nobody needs a developer for it | Clicked through |
| S-73 | always | accounts | Whoever is in charge sets the product's logo and its languages, and switches its parts on and off, in the product itself. Where it serves customer companies, each company does that for itself | Clicked through: a new logo, a language and a part that is switched off show for everybody |
| S-26 | always | messages, sells, services | A page shows what failed or waits, why, and "Try again" | Failures caused on purpose |
| S-27 | offered | accounts | A notice for everybody, such as "Closed on Monday" | Clicked through |
| S-28 | offered | accounts | See the product as one of its users sees it. Only looking, and it is recorded | Tests, also that nothing can be changed |

## 5. History

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-29 | always | accounts | Who did what and when, for everything that touches money, access or personal data, and for each change to a setting of the product. It has a search, and nobody can change it | Tests, one for each such action and for a changed setting |
| S-65 | always | accounts | The history and the monitoring are services of their own. The other parts hand them their entries through a queue and go on at once: nothing waits for them, and nothing is lost while they are down | The history service is stopped while people work: everything goes on, and each entry is there when it runs again |
| S-30 | offered | accounts | The page of a thing shows what was changed on it, before and after | Clicked through |

## 6. Messages

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-31 | always | messages | One list names each message: its text, who gets it, when, and which way it goes | A test for each line |
| S-32 | always | messages | People switch off what they don't need. What the service itself needs, such as a receipt or a new password, stays on | Clicked through |
| S-33 | always | messages | The sender is a name that people know, and an answer reaches somebody | Looked at in a real mailbox |
| S-34 | always | messages | Advertising only after a yes. One click ends it | Tests without a yes, and after the click |
| S-35 | asked | messages | Which ways besides email: SMS, WhatsApp, or on the phone's screen? Each costs money or needs a contract | A real message on a test number |
| S-66 | always | messages | Each way of sending, such as email, SMS or WhatsApp, is a connector. Whoever is in charge sets it up in the product: the provider, its keys and the sender. A new way or another provider needs no new release | A second provider is set up in the product, and a test message goes out through it |
| S-36 | offered | messages | The news of a day in one message, and no messages at night | Tests with a clock that is set |

## 7. Money

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-37 | always | sells | The whole price with tax is shown before anybody pays | Clicked through |
| S-38 | always | sells | Nobody pays twice, and nobody pays without getting what they paid for | Tests with a lost answer, a double click, and a provider that is down |
| S-39 | always | sells | Card data stays with the payment provider | A look at everything that is sent and saved |
| S-40 | always | sells | The product's sums are compared with the provider's every day. The owner sees each difference | A test with a difference made on purpose |
| S-41 | always | sells | Ending takes no more steps than buying, and it says until when everything still works | Clicked through |
| S-80 | asked | sells | In which countries is it sold, and in which currencies? | A purchase from each country, with its currency and its tax |
| S-67 | asked | sells | Which payment provider at the start, such as PayPal or Razorpay? Each needs a contract, and not every one works in every country | A test payment with that provider |
| S-68 | always | sells | Each payment provider is a connector. The owner sets up any of them in the product, and changes from one to another without a change to the code and without a new release. What was paid before stays with its provider | A second provider is switched on: the next payment goes through it, and an earlier one can still be paid back |
| S-42 | asked | sells | Receipt or invoice? In whose name, with which tax? (An expert has to confirm this) | One of each kind, read by that expert |
| S-43 | asked | sells | Who gets money back, until when, and who decides? | Clicked through |
| S-44 | asked | sells | What happens when a payment fails: how often is it tried again, and when does access end? | Tests with a clock that is set |
| S-45 | asked | sells | Does a new price count for those who bought before, and from when? | Tests |
| S-46 | offered | sells | A file for the accountant | Its sums compared with the product's |

## 8. Data

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-47 | asked | accounts | How many people use it, how many at the same moment, and how much is added in a year? | A load test with these numbers, three years ahead |
| S-48 | asked | accounts | After a failure, how much data may be lost at most, and how soon must it run again? | A backup really restored, and the time taken |
| S-81 | asked | accounts | Is there an older system or a file whose data must come along at the start? How much is it, and who checks that everything arrived? Bringing it over is a piece of work of its own, a migration with its own request, and no part of building the product | That request is named. A copy of the old data is brought in, and counted on both sides |
| S-82 | asked | accounts | In which country must the data lie, and may any of it leave that country? The suggestion is the country where its users are | A look at where each store and each service of others runs |
| S-49 | always | files, accounts | It says which files work and how large they may be. A harmful file is refused. Only those who may see a thing can open its files. A profile photo and the product's logo are such files too | Tests with a wrong, a harmful and somebody else's file, and with a wrong and a harmful photo and logo |
| S-50 | offered | accounts | Bring in what one has from Excel: a look before it is saved, and a list of the lines that didn't work | Clicked through with a file full of mistakes |
| S-51 | offered | accounts | Save any list as a file, as it is searched and filtered, the history too | Clicked through, also with 100,000 entries |
| S-52 | offered | accounts | What was deleted by mistake can be brought back for 30 days | Clicked through |

## 9. Privacy

The points stand in the pack `personal-data` (P1 to P10): what is collected and why, the notice, consent, what people can ask for, when data is deleted, and what happens after a leak. The pack counts for every product that knows anything about a person, so they aren't repeated here.

## 10. Services of others

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-74 | asked | every | Which other systems must it work with, such as an accounting program, a calendar or programs of the person's own company? For each one: what does it get from there, and what does it send there? | Each connection is tried with a test account of that system, and once while that system doesn't answer |
| S-53 | always | services | One list names each service: what for, what it gets to know, what it costs, and who has the contract | The list compared with what the running product calls |
| S-83 | always | services | Each connection to another system is a connector, like those for messages and payments. Whoever is in charge sets it up in the product, with its address and keys, tries it out and switches it off | A connection is set up, tried and switched off in the product, without a new release |
| S-54 | offered | accounts | Other programs can read and add things, with a key that can be taken back | Tests with a key, and after its end |
| S-84 | offered | accounts | Other systems are told when something happens, such as a new order. What didn't arrive is sent again, and a page shows what went out | A receiver that is down for an hour gets everything afterwards, once |

## 11. Help

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-55 | always | every | A new user gets the first useful result without help | Somebody who never saw it tries |
| S-56 | always | accounts | Every page has a way to say that something is wrong. The page and the time go along | Clicked through |
| S-57 | asked | accounts | Who answers people that need help, where, and how soon? | A test message arrives there |
| S-58 | offered | accounts | People read what is new, and whether everything runs | Clicked through |
| S-69 | offered | accounts | A tour shows a new user around, and can be started again later | Clicked through as a new user |
| S-70 | offered | accounts | Help pages about the product, with a search. Each page of the product opens the help that belongs to it | Clicked through, and three things are looked up |
| S-71 | asked | accounts | Should a chat bot answer questions about the product? It uses an AI service, which costs money for each answer and reads what people ask | Twenty usual questions are asked, and one that it must not answer |

## 12. Languages and places

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-59 | asked | every | Which languages, and who checks the words? | Every page opened in each language |
| S-60 | always | every | Names, addresses and phone numbers of any country fit in. Everybody sees times in their own time zone | Tests with people in three countries |
