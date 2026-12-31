# Stockroom: know who has what

## The problem
The list of equipment is a spreadsheet. Nobody sees for sure who has an item.

## Users
- **Admin:** keeps the list, gives items out and takes them back.
- **Member:** sees the items that they have.

## Requirements

### REQ-1: Add and change an item
- Screen: yes
- REQ-1.a: An item has a number, a name, a kind (Laptop, Phone, Screen or Other) and a note that may stay empty. The number and the name have at most 100 characters, the note 500. After adding it, it's in the list.
- REQ-1.b: All four can be changed later.
- REQ-1.c: Within a company, a number belongs to one item.

### REQ-2: See all items
- Screen: yes
- REQ-2.a: The list shows the number, the name, the kind and who has the item, or that it's free.
- REQ-2.b: Admins search by number, name and holder, and show only the free ones or those given out.

### REQ-3: Give an item out
- Screen: yes
- REQ-3.a: An admin gives a free item to a person of their team.
- REQ-3.b: One person at a time has an item.

### REQ-4: Take an item back
- Screen: yes
- REQ-4.a: One click takes it back. Then it's free.

### REQ-5: My equipment
- Screen: yes
- REQ-5.a: Everybody sees a list of the items that they have themselves. Only admins see the other pages.

## How big it gets
A company has up to 20,000 items and 2,000 people.

## Not included
Return dates, repairs, labels to print, and messages to people.
