# Object-Oriented Design Problems (6 Reference Solutions)

Source: `donnemartin/system-design-primer/solutions/object_oriented_design/`.

---

## 1. Design a Hash Map (`hash_table/hash_map.py`)
- **Constraints:** Integer keys only; collision resolution via chaining; fixed table size (no dynamic resizing/load factor); valid inputs; fits in memory.
- **Design:**
  - `Item(key, value)` stored in `table = [[] for _ in range(size)]`.
  - `_hash_function(key) -> key % self.size`.
  - `set(key, value)`: scan bucket list; update existing key in place, else append `Item(key, value)`.
  - `get(key)`: scan bucket; return `item.value` or raise `KeyError`.
  - `remove(key)`: scan bucket with index; `del bucket[index]` or raise `KeyError`.
- **Follow-up probes:** How to support arbitrary hashable keys? How to trigger resizing on load factor $> 0.75$? Open addressing vs. chaining trade-offs?

---

## 2. Design an LRU Cache (`lru_cache/lru_cache.py`)
- **Constraints:** Caches web query results; valid inputs; fits in memory; $O(1)$ `get` and `set`.
- **Design:**
  - `Node(results)` + `LinkedList` (`head`, `tail`, `move_to_front`, `append_to_front`, `remove_from_tail`).
  - `Cache(MAX_SIZE)` holds `size`, `lookup: dict[query, Node]`, and `linked_list`.
  - `get(query)`: lookup node; if missing return `None`; else `move_to_front(node)` and return `node.results`.
  - `set(results, query)`: if exists, update `node.results` and `move_to_front(node)`; else if `size == MAX_SIZE`, evict `tail` from `lookup` and `linked_list` before `append_to_front(new_node)` and storing in `lookup`.
- **Follow-up probes:** Thread safety (locks/sharded locks)? TTL expiration? Distributed sharding via consistent hashing?

---

## 3. Design a Call Center (`call_center/call_center.py`)
- **Constraints:** Employee tiers: `Operator` → `Supervisor` → `Director`. Operators take initial calls; escalate to Supervisor if unavailable/unable, then Director (Directors can handle any call). Unanswered calls go to a queue. (Ask about VIP priority queue as extension.)
- **Design:**
  - `Rank(Enum)`: `OPERATOR = 0`, `SUPERVISOR = 1`, `DIRECTOR = 2`; `CallState(Enum)`: `READY`, `IN_PROGRESS`, `COMPLETE`.
  - `Employee(ABC)` (`employee_id`, `name`, `rank`, `call`, `call_center`) with `take_call`, `complete_call`, abstract `escalate_call()`.
    - `Operator.escalate_call()` → `call.rank = Rank.SUPERVISOR` + re-dispatch.
    - `Supervisor.escalate_call()` → `call.rank = Rank.DIRECTOR` + re-dispatch.
    - `Director.escalate_call()` → raises `NotImplementedError`.
  - `Call(rank, state)` and `CallCenter(operators, supervisors, directors)` with `queued_calls = deque()`, `dispatch_call(call)` (routes to free employee at `call.rank` or next tier up, else queues), and `notify_call_completed(call)` (drains `queued_calls`).

---

## 4. Design a Deck of Cards (`deck_of_cards/deck_of_cards.py`)
- **Constraints:** Standard 52-card deck (`2–10`, `J`, `Q`, `K`, `A` across 4 suits), generic base design extended to **Blackjack**.
- **Design:**
  - `Suit(Enum)` (`HEART`, `DIAMOND`, `CLUB`, `SPADE`).
  - `Card(ABC)` (`value`, `suit`, `is_available`) with `@property @abstractmethod def value(self)`.
  - `Deck(cards)` with `remaining_cards()`, `deal_card()`, `shuffle()`.
  - `Hand(cards)` with `add_card(card)` and `score()`.
  - **Blackjack extensions:**
    - `BlackJackCard(Card)`: `is_ace()`, `is_face_card()`, `value` returns `1` for Ace, `10` for face cards.
    - `BlackJackHand(Hand)`: computes `possible_scores()` treating Aces as `1` or `11`, returning highest score $\le 21$ (or lowest bust score $> 21$).

---

## 5. Design a Parking Lot (`parking_lot/parking_lot.py`)
- **Constraints:** Vehicles: `Motorcycle`, `Car`, `Bus`. Multi-level lot. Spot compatibility:
  - `Motorcycle` spot → Motorcycle only.
  - `Compact` spot → Motorcycle, Car.
  - `Large` spot → Motorcycle, Car; **Bus** requires **5 consecutive `Large` spots** in the same row.
- **Design:**
  - `VehicleSize(Enum)`: `MOTORCYCLE`, `COMPACT`, `LARGE`.
  - `Vehicle(ABC)` (`vehicle_size`, `license_plate`, `spot_size`, `spots_taken`, `can_fit_in_spot(spot)`, `clear_spots()`): `Motorcycle` (`spot_size=1`), `Car` (`spot_size=1`), `Bus` (`spot_size=5`).
  - `ParkingLot(levels)` → `Level(floor, num_spots)` → `ParkingSpot(level, row, spot_number, spot_size, vehicle_size)` with `is_available()`, `park_vehicle()`, `remove_vehicle()`.
  - `Level.park_vehicle(vehicle)` delegates to `_find_available_spot(vehicle)` (checks contiguous `spots_needed` in same row) and `_park_starting_at_spot(spot, vehicle)`.

---

## 6. Design an Online Chat Server (`online_chat/online_chat.py`)
- **Constraints:** Text conversations only. User CRUD; friend requests (send/approve/reject) + remove friend; group chats (create, invite friends, post message); 1-to-1 private chats (invite friend, post message).
- **Design:**
  - `RequestStatus(Enum)`: `UNREAD`, `READ`, `ACCEPTED`, `REJECTED`.
  - `UserService`: manages `users_by_id`, `add_user`, `remove_user`, `add_friend_request`, `approve_friend_request`, `reject_friend_request`.
  - `User`: holds `friends_by_id`, `friend_ids_to_private_chats`, `group_chats_by_id`, `received_friend_requests_by_friend_id`, `sent_friend_requests_by_friend_id`, and `message_user` / `message_group_chat`.
  - `Chat(ABC)` (`chat_id`, `users`, `messages`) → `PrivateChat(first_user, second_user)` and `GroupChat` (`add_user`, `remove_user`).
  - `Message(message_id, message, timestamp)` and `AddRequest(from_user_id, to_user_id, request_status, timestamp)`.
- **Follow-up probes:** How to persist messages (SQL vs. wide-column NoSQL), push messages in real time (WebSockets/long-polling), handle read receipts and multi-device sync?
