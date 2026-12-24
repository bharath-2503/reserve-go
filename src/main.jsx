import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  CalendarCheck,
  Search,
  Scissors,
  BedDouble,
  Building2,
  MapPin,
  LayoutGrid,
  ArrowUpRight,
  X,
  CalendarDays,
  Heart,
  ArrowRight,
} from "lucide-react";

const types = {
  all: ["All services", LayoutGrid],
  barber: ["Barber shops", Scissors, "appointment"],
  hotel: ["Hotels", BedDouble, "night"],
  hall: ["Function halls", Building2, "day"],
};
const money = (x) => "₹" + x.toLocaleString("en-IN");
const today = () => new Date(Date.now() + 19800000).toISOString().slice(0, 10);
function App() {
  const [data, set] = useState({ services: [], bookings: [] }),
    [page, go] = useState(location.hash.slice(1)),
    [err, error] = useState(""),
    [notice, inform] = useState(""),
    [busy, wait] = useState(false),
    [kind, filter] = useState("all"),
    [q, query] = useState(""),
    [search, find] = useState(""),
    [saved, save] = useState(
      JSON.parse(localStorage.getItem("favorites") || "[]"),
    ),
    [date, day] = useState(today),
    [end, until] = useState(""),
    [sort, order] = useState("");
  const { user, services, bookings } = data;
  const s = services.find((x) => "book-" + x.id === page);
  const auth =
    page === "login" ||
    page === "register" ||
    (!user && (s || page === "bookings") && data.csrf);
  const reg = page === "register";
  const nights =
    s?.kind === "hotel"
      ? Math.max(0, (Date.parse(end) - Date.parse(date)) / 86400000) || 0
      : 1;
  async function call(body, next) {
    wait(true);
    error("");
    try {
      let r = await fetch(
        "/api/state",
        body
          ? {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": data.csrf,
              },
              body: JSON.stringify(body),
            }
          : { cache: "no-store" },
      );
      let result = await r.json();
      if (!r.ok) throw Error(result.error);
      set(result);
      if (body?.action === "reserve") inform("Booking requested. Your reservation is pending confirmation.");
      if (body?.action === "cancel") inform("Reservation cancelled.");
      if (body?.action === "logout") inform("");
      if (next !== undefined) {
        sessionStorage.removeItem("return");
        location.hash = next;
      }
    } catch (e) {
      error(
        e instanceof SyntaxError
          ? "Unable to load bookings. Refresh and try again."
          : e.message,
      );
    } finally {
      wait(false);
    }
  }
  useEffect(() => {
    function route() {
      if (location.hash !== "#bookings") inform("");
      go(location.hash.slice(1));
      error("");
      window.scrollTo(0, 0);
      if (location.hash === "#bookings" || !location.hash) call();
    }
    window.addEventListener("hashchange", route);
    call();
    return () => window.removeEventListener("hashchange", route);
  }, []);
  function toggle(id) {
    let list = saved.includes(id)
      ? saved.filter((x) => x !== id)
      : [...saved, id];
    save(list);
    localStorage.setItem("favorites", JSON.stringify(list));
  }
  const list = services.filter(
    (x) =>
      (page !== "saved" || saved.includes(x.id)) &&
      (kind === "all" || kind === x.kind) &&
      [x.name, x.area, types[x.kind][0]]
        .join(" ")
        .toLowerCase()
        .includes(search.toLowerCase()),
  );
  if (sort)
    list.sort((a, b) =>
      sort === "low" ? a.price - b.price : b.price - a.price,
    );
  const warning = err && <p role="alert">{err}</p>;
  function reset() {
    filter("all");
    query("");
    find("");
  }
  const form = (e) => Object.fromEntries(new FormData(e.currentTarget));
  return (
    <>
      <header>
        <nav>
          <a className="logo" href="#" onClick={reset}>
            <CalendarCheck />
            <span>Reserve <em>go</em></span>
          </a>
          <div className="links">
            <a href="#" className={!page ? "active" : ""} onClick={reset}>
              Explore
            </a>
            <a
              href="#saved"
              className={page === "saved" ? "active" : ""}
              onClick={reset}
            >
              <Heart />
              Saved
            </a>
            <a className={page === "bookings" ? "active" : ""} href="#bookings">
              <CalendarDays />
              My bookings
            </a>
          </div>
          {user ? (
            <button onClick={() => call({ action: "logout" }, "")}>
              Log out
            </button>
          ) : (
            <>
              <a href="#login">Log in</a>
              <a className="btn" href="#register">
                Sign up
              </a>
            </>
          )}
        </nav>
      </header>
      <main>
        {auth ? (
          <form
            className="panel"
            key={page}
            onSubmit={(e) => {
              e.preventDefault();
              call(
                { ...form(e), action: reg ? "register" : "login" },
                s
                  ? page
                  : page === "bookings"
                    ? "bookings"
                    : sessionStorage.getItem("return") || "",
              );
            }}
          >
            <h1>{reg ? "Create account" : "Welcome back"}</h1>
            <p>
              {s
                ? "Sign in to reserve " + s.name
                : "Manage your reservations in one place."}
            </p>
            <label>
              Email
              <input name="email" type="email" autoComplete="email" required />
            </label>
            <label>
              Password
              <input
                name="password"
                type="password"
                minLength={reg ? 8 : 1}
                autoComplete={reg ? "new-password" : "current-password"}
                required
              />
            </label>
            {reg && (
              <label>
                Confirm password
                <input
                  required
                  name="confirm"
                  type="password"
                  autoComplete="new-password"
                />
              </label>
            )}
            {warning}
            <button className="btn" disabled={busy || !data.csrf}>
              {reg ? "Sign up" : "Log in"}
            </button>
            <a
              href={reg ? "#login" : "#register"}
              onClick={() =>
                sessionStorage.setItem(
                  "return",
                  s || page === "bookings"
                    ? page
                    : sessionStorage.getItem("return") || "",
                )
              }
            >
              {reg ? "Already registered? Log in" : "New here? Create account"}
            </a>
          </form>
        ) : s ? (
          <form
            className="panel"
            onSubmit={(e) => {
              e.preventDefault();
              call(
                { ...form(e), action: "reserve", id: s.id, price: s.price },
                "bookings",
              );
            }}
          >
            <a href="#">← Explore</a>
            <img src={s.image} alt={s.name} />
            <h1>{s.name}</h1>
            <p>
              {s.area} · {money(s.price)} per {types[s.kind][2]}
            </p>
            {s.description}
            <label>
              {s.kind === "hotel" ? "Check-in" : "Date"}
              <input
                type="date"
                name="date"
                min={today()}
                required
                value={date}
                onChange={(e) => {day(e.target.value); if (end <= e.target.value) until("");}}
              />
            </label>
            {s.kind === "hotel" && (
              <label>
                Checkout
                <input
                  type="date"
                  name="until"
                  required
                  min={date ? new Date(Date.parse(date) + 86400000).toISOString().slice(0,10) : today()}
                  value={end}
                  onChange={(e) => until(e.target.value)}
                />
              </label>
            )}
            {s.kind === "barber" ? (
              <label>
                Appointment time (IST)
                <select name="hour">
                  {Array.from({ length: 10 }, (_, i) => (
                    <option key={i} value={9 + i}>
                      {9 + i}:00 – {10 + i}:00
                    </option>
                  ))}
                </select>
              </label>
            ) : (
              <label>
                Guests (up to {s.capacity})
                <input
                  name="guests"
                  type="number"
                  min="1"
                  max={s.capacity}
                  defaultValue="1"
                  required
                />
              </label>
            )}
            {warning}
            <button className="btn" disabled={busy || !nights}>
              Request booking · {money(nights * s.price)}
            </button>
            <small>Pay at the venue after confirmation.</small>
          </form>
        ) : page === "bookings" ? (
          <section>
            <h1>My bookings</h1>
            <p>{user} · All times in IST</p>
            {warning}
            {notice && <p role="status" className="notice">{notice}</p>}
            {!bookings.length && (
              <p>
                No reservations yet. <a href="#">Explore services</a>
              </p>
            )}
            {bookings.map((b) => (
              <article key={b.id}>
                <div>
                  <strong>
                    {b.name} · #B{b.id}
                  </strong>
                  <p>
                    {b.start.slice(0, 16).replace("T", " ")} →{" "}
                    {b.end.slice(0, 16).replace("T", " ")} · {b.guests} guest(s)
                  </p>
                  {money(b.total)} · <b>{b.status}</b>
                </div>
                {b.status !== "cancelled" && new Date(b.end) > new Date() && (
                  <button
                    disabled={busy}
                    onClick={() =>
                      confirm("Cancel this reservation?") &&
                      call({ action: "cancel", id: b.id })
                    }
                  >
                    Cancel booking
                  </button>
                )}
              </article>
            ))}
          </section>
        ) : (
          <>
            {page !== "saved" && (
              <div className="hero">
                <h1>
                  One search.
                  <br />
                  <span>Three ways to book.</span>
                </h1>
                <p>
                  Book a haircut, a hotel stay or a function hall in Chennai.
                </p>
                <form
                  className="search"
                  onSubmit={(e) => {
                    e.preventDefault();
                    find(q.trim());
                    document
                      .getElementById("results")
                      .scrollIntoView({ behavior: "smooth" });
                  }}
                >
                  <Search />
                  <input
                    aria-label="Search services"
                    placeholder="Search services or areas"
                    value={q}
                    onChange={(e) => query(e.target.value)}
                  />
                  {q && (
                    <button
                      type="button"
                      aria-label="Clear search"
                      onClick={() => {
                        query("");
                        find("");
                      }}
                    >
                      <X />
                    </button>
                  )}
                  <button className="btn">
                    Search
                    <ArrowRight />
                  </button>
                </form>
              </div>
            )}
            <section id="results">
              <div className="row">
                <h2>
                  {page === "saved"
                    ? "Saved services"
                    : search
                      ? "Search results"
                      : "Explore services"}
                </h2>
                <select
                  aria-label="Sort by price"
                  value={sort}
                  onChange={(e) => order(e.target.value)}
                >
                  <option value="">Featured</option>
                  <option value="low">Price · Low to high</option>
                  <option value="high">Price · High to low</option>
                </select>
              </div>
              <div className="tabs">
                {Object.entries(types).map(([key, [name, Icon]]) => (
                  <button
                    key={key}
                    className={kind === key ? "selected" : ""}
                    onClick={() => filter(key)}
                  >
                    <Icon />
                    {name}
                  </button>
                ))}
              </div>
              {warning}
              {!data.csrf && !err && "Loading services…"}
              {data.csrf && !list.length && (
                <p>
                  No matching services.{" "}
                  <a href="#" onClick={reset}>
                    View all services
                  </a>
                </p>
              )}
              <div className="grid">
                {list.map((x) => {
                  let [label, Icon, unit] = types[x.kind];
                  return (
                    <div className="card" key={x.id}>
                      <div className="photo">
                        <img src={x.image} alt={x.name} />
                        <span>
                          <Icon />
                          {label.slice(0, -1)}
                        </span>
                        <button
                          aria-label={"Save " + x.name}
                          aria-pressed={saved.includes(x.id)}
                          onClick={() => toggle(x.id)}
                        >
                          <Heart
                            fill={saved.includes(x.id) ? "#e54b65" : "none"}
                          />
                        </button>
                      </div>
                      <h3>{x.name}</h3>
                      <p>
                        <MapPin />
                        {x.area}
                      </p>
                      <div className="row">
                        <div>
                          <strong>{money(x.price)}</strong> / {unit}
                        </div>
                        <a href={"#book-" + x.id}>
                          Book now
                          <ArrowUpRight />
                        </a>
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>
          </>
        )}
      </main>
      <footer>
        Reserve go <a href="/admin/">Admin panel</a>
      </footer>
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);
