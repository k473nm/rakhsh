import { useCallback, useEffect, useMemo, useRef, useState } from "react";\nimport type { FormEvent, ReactNode } from "react";
import {
  Activity, ArrowDown, ArrowUpLeft, Bot, Check, CheckCircle2, ChevronDown,
  CircleHelp, Clock3, Command, Cpu, Github, LayoutDashboard, LoaderCircle,
  Menu, MessageSquare, MoreHorizontal, Plus, Send, Settings2, ShieldCheck,
  Sparkles, Workflow, X, XCircle, Zap
} from "lucide-react";

type Message = { role: "user" | "assistant"; content: string };
type Goal = { id: number; title: string; description?: string; status: string };
type Task = { id: number; title: string; tool?: string | null; error?: string | null };
type Connector = { available: boolean; configured: boolean };

type Page = "chat" | "overview" | "approvals" | "integrations" | "settings";

const API = "";
const createSessionId = () =>
  `rakhsh_${crypto.randomUUID?.().replace(/-/g, "") ?? Date.now().toString(36)}`;

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers }
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(typeof body.detail === "string" ? body.detail : "ارتباط با سرور برقرار نشد.");
  }
  return body as T;
}

const navItems: { id: Page; label: string; icon: typeof MessageSquare }[] = [
  { id: "chat", label: "گفت‌وگو", icon: MessageSquare },
  { id: "overview", label: "نمای کلی", icon: LayoutDashboard },
  { id: "approvals", label: "تأیید عملیات", icon: ShieldCheck },
  { id: "integrations", label: "اتصال‌ها", icon: Workflow },
  { id: "settings", label: "تنظیمات", icon: Settings2 }
];

function App() {
  const [page, setPage] = useState<Page>("chat");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [sessionId, setSessionId] = useState(
    () => sessionStorage.getItem("rakhsh-session") || createSessionId()
  );
  const [messages, setMessages] = useState<Message[]>([]);
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const [chatError, setChatError] = useState("");
  const [health, setHealth] = useState<"checking" | "online" | "offline">("checking");
  const [approvals, setApprovals] = useState<Task[]>([]);
  const [connectors, setConnectors] = useState<Record<string, Connector>>({});
  const [goals, setGoals] = useState<Goal[]>([]);
  const [goalTitle, setGoalTitle] = useState("");
  const [goalDescription, setGoalDescription] = useState("");
  const [goalBusy, setGoalBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [busyTask, setBusyTask] = useState<number | null>(null);
  const endRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const loadMessages = useCallback(async (id: string) => {
    try {
      const result = await request<{ messages: Message[] }>(
        `/chat/history/${encodeURIComponent(id)}`
      );
      setMessages(result.messages);
    } catch {
      setMessages([]);
    }
  }, []);

  const refreshData = useCallback(async () => {
    try {
      const [healthResult, approvalResult, connectorResult, goalResult] = await Promise.all([
        request<{ status: string }>("/health"),
        request<Task[]>("/approvals"),
        request<Record<string, Connector>>("/connectors"),
        request<Goal[]>("/goals")
      ]);
      setHealth(healthResult.status === "ok" ? "online" : "offline");
      setApprovals(approvalResult);
      setConnectors(connectorResult);
      setGoals(goalResult);
    } catch {
      setHealth("offline");
    }
  }, []);

  useEffect(() => {
    sessionStorage.setItem("rakhsh-session", sessionId);
    void loadMessages(sessionId);
  }, [sessionId, loadMessages]);

  useEffect(() => {
    void refreshData();
    const timer = window.setInterval(() => void refreshData(), 30000);
    return () => window.clearInterval(timer);
  }, [refreshData]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, sending]);

  const configuredCount = useMemo(
    () => Object.values(connectors).filter((item) => item.configured).length,
    [connectors]
  );

  async function sendMessage(event?: FormEvent) {
    event?.preventDefault();
    const content = draft.trim();
    if (!content || sending) return;
    const nextMessages: Message[] = [...messages, { role: "user", content }];
    setMessages(nextMessages);
    setDraft("");
    setSending(true);
    setChatError("");
    try {
      const result = await request<{ reply: string }>("/chat/messages", {
        method: "POST",
        body: JSON.stringify({ session_id: sessionId, message: content })
      });
      setMessages((current) => [...current, { role: "assistant", content: result.reply }]);
    } catch (error) {
      const message = error instanceof Error ? error.message : "خطای نامشخص";
      setChatError(message);
      setMessages((current) => [
        ...current,
        { role: "assistant", content: `فعلاً نتوانستم پاسخ بدهم. ${message}` }
      ]);
    } finally {
      setSending(false);
      inputRef.current?.focus();
    }
  }

  function newChat() {
    setSessionId(createSessionId());
    setMessages([]);
    setChatError("");
    setPage("chat");
    setSidebarOpen(false);
  }

  async function submitGoal(event: FormEvent) {
    event.preventDefault();
    if (!goalTitle.trim() || goalBusy) return;
    setGoalBusy(true);
    setNotice("");
    try {
      await request("/goals", {
        method: "POST",
        body: JSON.stringify({ title: goalTitle.trim(), description: goalDescription.trim() })
      });
      setGoalTitle("");
      setGoalDescription("");
      setNotice("هدف با موفقیت ثبت شد.");
      await refreshData();
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "ثبت هدف انجام نشد.");
    } finally {
      setGoalBusy(false);
    }
  }

  async function decideTask(taskId: number, approved: boolean) {
    setBusyTask(taskId);
    try {
      await request(`/tasks/${taskId}/approve`, {
        method: "POST",
        body: JSON.stringify({ approved })
      });
      await refreshData();
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "عملیات ناموفق بود.");
    } finally {
      setBusyTask(null);
    }
  }

  const activeTitle = navItems.find((item) => item.id === page)?.label ?? "رخش";

  return (
    <div className="app-shell">
      {sidebarOpen && <button className="mobile-scrim" aria-label="بستن منو" onClick={() => setSidebarOpen(false)} />}
      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-mark"><Bot size={23} strokeWidth={1.8} /></div>
          <div><strong>رخش</strong><span>RAKHSH AI</span></div>
          <button className="icon-button mobile-close" onClick={() => setSidebarOpen(false)} aria-label="بستن"><X size={18}/></button>
        </div>

        <button className="new-chat-button" onClick={newChat}>
          <Plus size={17} /> گفت‌وگوی جدید <span>⌘ K</span>
        </button>

        <div className="nav-caption">فضای کاری</div>
        <nav className="main-nav">
          {navItems.map(({ id, label, icon: Icon }) => (
            <button key={id} className={`nav-item ${page === id ? "active" : ""}`} onClick={() => { setPage(id); setSidebarOpen(false); }}>
              <Icon size={18} strokeWidth={1.8} />
              <span>{label}</span>
              {id === "approvals" && approvals.length > 0 && <b className="nav-count">{approvals.length}</b>}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="model-card">
            <div className="model-icon"><Cpu size={17}/></div>
            <div className="model-copy"><strong>مدل محلی</strong><span>Ollama · Qwen 2.5</span></div>
            <span className={`pulse-dot ${health}`}/>
          </div>
          <div className="profile-row">
            <div className="avatar">K</div>
            <div className="profile-copy"><strong>فضای شخصی</strong><span>Local workspace</span></div>
            <MoreHorizontal size={18} className="muted-icon"/>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-start">
            <button className="icon-button menu-button" onClick={() => setSidebarOpen(true)} aria-label="منو"><Menu size={20}/></button>
            <div className="breadcrumb">رخش <span>/</span> <strong>{activeTitle}</strong></div>
          </div>
          <div className="topbar-end">
            <div className={`connection-pill ${health}`}><i/> {health === "online" ? "متصل" : health === "offline" ? "قطع ارتباط" : "در حال اتصال"}</div>
            <button className="icon-button" aria-label="راهنما" title="راهنما"><CircleHelp size={18}/></button>
          </div>
        </header>

        <div className="page-content">
          {page === "chat" && (
            <section className="chat-page">
              <div className="chat-heading">
                <div><div className="eyebrow"><Sparkles size={14}/> دستیار هوشمند شخصی</div><h1>چه کاری از دستم برمیاد؟</h1><p>ایده‌ات را بگو؛ با هم به یک برنامهٔ قابل اجرا تبدیلش می‌کنیم.</p></div>
                <div className="heading-orb"><Bot size={34}/><span/></div>
              </div>

              <div className={`chat-workspace ${messages.length ? "has-messages" : ""}`}>
                <div className="messages-area">
                  {messages.length === 0 ? (
                    <div className="welcome-panel">
                      <div className="welcome-symbol"><Zap size={24}/></div>
                      <h2>سلام! من رخش هستم.</h2>
                      <p>می‌توانی دربارهٔ ایده‌هایت گفت‌وگو کنی، سؤال بپرسی یا برای یک هدف برنامه‌ریزی کنیم.</p>
                      <div className="suggestion-grid">
                        {[
                          ["معرفی رخش", "خودت را معرفی کن و بگو چه قابلیت‌هایی داری."],
                          ["برنامه‌ریزی", "برای توسعه یک پروژه نرم‌افزاری برنامه‌ریزی کن."],
                          ["یادگیری", "یادگیری ماشین و یادگیری تقویتی چه تفاوتی دارند؟"]
                        ].map(([label, prompt]) => (
                          <button key={label} className="suggestion-card" onClick={() => { setDraft(prompt); inputRef.current?.focus(); }}>
                            <span>{label}</span><ArrowUpLeft size={15}/>
                            <small>{prompt}</small>
                          </button>
                        ))}
                      </div>
                    </div>
                  ) : (
                    <div className="message-list">
                      {messages.map((message, index) => (
                        <article key={`${sessionId}-${index}`} className={`message-row ${message.role}`}>
                          <div className="message-avatar">{message.role === "assistant" ? <Bot size={17}/> : "K"}</div>
                          <div className="message-body">
                            <div className="message-author">{message.role === "assistant" ? "رخش" : "شما"} <span>{message.role === "assistant" ? "دستیار هوشمند" : "همین حالا"}</span></div>
                            <div className="message-content">{message.content}</div>
                          </div>
                        </article>
                      ))}
                      {sending && <div className="typing-row"><span/><span/><span/> رخش در حال فکر کردن است…</div>}
                      <div ref={endRef}/>
                    </div>
                  )}
                </div>

                <form className="composer" onSubmit={sendMessage}>
                  <textarea
                    ref={inputRef}
                    value={draft}
                    onChange={(event) => setDraft(event.target.value)}
                    onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); void sendMessage(); } }}
                    placeholder="پیامت را برای رخش بنویس…"
                    rows={2}
                    maxLength={4000}
                    disabled={sending}
                  />
                  <div className="composer-footer">
                    <div className="composer-hint"><span>Enter</span> برای ارسال · Shift + Enter برای خط جدید</div>
                    <button className="send-button" type="submit" disabled={!draft.trim() || sending} aria-label="ارسال پیام">
                      {sending ? <LoaderCircle size={18} className="spin"/> : <Send size={17}/>}
                    </button>
                  </div>
                </form>
                <div className="privacy-note"><ShieldCheck size={13}/> گفت‌وگو در حافظهٔ محلی رخش ذخیره می‌شود.</div>
                {chatError && <div className="inline-alert"><XCircle size={15}/>{chatError}</div>}
              </div>
            </section>
          )}

          {page === "overview" && (
            <section className="section-page">
              <div className="section-heading"><div><div className="eyebrow"><Activity size={14}/> وضعیت سیستم</div><h1>نمای کلی</h1><p>وضعیت فعلی هسته و فعالیت‌های رخش</p></div><button className="outline-button" onClick={() => void refreshData()}><Activity size={15}/> به‌روزرسانی</button></div>
              <div className="stats-grid">
                <StatCard icon={<MessageSquare/>} label="وضعیت ارتباط" value={health === "online" ? "آنلاین" : "آفلاین"} tone={health === "online" ? "green" : "amber"}/>
                <StatCard icon={<Workflow/>} label="اتصال‌های فعال" value={String(configuredCount)} detail="سرویس پیکربندی‌شده"/>
                <StatCard icon={<ShieldCheck/>} label="در انتظار تأیید" value={String(approvals.length)} detail="عملیات حساس"/>
                <StatCard icon={<Command/>} label="هدف‌های ثبت‌شده" value={String(goals.length)} detail="در حافظه رخش"/>
              </div>
              <div className="content-card"><div className="card-title-row"><div><h2>هدف‌های اخیر</h2><p>آخرین هدف‌های ثبت‌شده در سیستم</p></div><span className="subtle-tag">ذخیره‌شده</span></div>
                {goals.length ? <div className="goal-list">{goals.slice(0,6).map(goal => <div className="goal-row" key={goal.id}><div className="goal-icon"><Workflow size={17}/></div><div className="goal-copy"><strong>{goal.title}</strong><span>{goal.description || "بدون توضیحات"}</span></div><span className="status-tag">{goal.status}</span></div>)}</div> : <EmptyState text="هنوز هدفی ثبت نشده است."/>}
              </div>
              <div className="content-card"><div className="card-title-row"><div><h2>ثبت هدف جدید</h2><p>هدف را به هسته اجرایی رخش ارسال کن.</p></div></div>
                <form className="goal-form" onSubmit={submitGoal}><input value={goalTitle} onChange={e=>setGoalTitle(e.target.value)} placeholder="مثلاً بررسی وضعیت یک مخزن گیت‌هاب" maxLength={200}/><textarea value={goalDescription} onChange={e=>setGoalDescription(e.target.value)} placeholder="توضیحات تکمیلی (اختیاری)" rows={3}/><button className="primary-button" disabled={goalBusy || !goalTitle.trim()}>{goalBusy ? <LoaderCircle className="spin" size={16}/> : <Plus size={16}/>} ثبت هدف</button></form>
                {notice && <p className="form-notice">{notice}</p>}
              </div>
            </section>
          )}

          {page === "approvals" && (
            <section className="section-page"><div className="section-heading"><div><div className="eyebrow"><ShieldCheck size={14}/> کنترل دسترسی</div><h1>تأیید عملیات</h1><p>عملیات حساس پیش از اجرا به تأیید تو نیاز دارند.</p></div><span className="count-chip">{approvals.length} مورد</span></div>
              <div className="content-card">{approvals.length ? <div className="approval-list">{approvals.map(task=><div className="approval-row" key={task.id}><div className="approval-icon"><ShieldCheck size={18}/></div><div className="approval-copy"><strong>{task.title}</strong><span>وظیفه #{task.id} · ابزار: {task.tool || "نامشخص"}</span>{task.error && <small>{task.error}</small>}</div><div className="approval-actions"><button className="approve-button" disabled={busyTask===task.id} onClick={()=>void decideTask(task.id,true)}>{busyTask===task.id?<LoaderCircle className="spin" size={15}/>:<Check size={15}/>} تأیید</button><button className="reject-button" disabled={busyTask===task.id} onClick={()=>void decideTask(task.id,false)}><X size={15}/> رد</button></div></div>)}</div>:<EmptyState text="هیچ عملیاتی در انتظار تأیید نیست."/>}</div>
            </section>
          )}

          {page === "integrations" && (
            <section className="section-page"><div className="section-heading"><div><div className="eyebrow"><Workflow size={14}/> اکوسیستم رخش</div><h1>اتصال‌ها</h1><p>وضعیت سرویس‌هایی که رخش می‌تواند به آن‌ها متصل شود.</p></div></div>
              <div className="integration-grid">{Object.entries(connectors).map(([name,item])=><div className="integration-card" key={name}><div className="integration-top"><div className="integration-icon">{name==="github"?<Github/>:<Workflow/>}</div><span className={`integration-status ${item.configured?"connected":""}`}>{item.configured?"پیکربندی شده":"نیازمند تنظیم"}</span></div><h3>{name==="github"?"GitHub":name==="telegram"?"Telegram":name}</h3><p>{item.configured?"اتصال آماده استفاده است.":"برای فعال‌سازی، تنظیمات اتصال را در محیط اجرا تکمیل کن."}</p></div>)}</div>
              {!Object.keys(connectors).length && <div className="content-card"><EmptyState text="اطلاعات اتصال‌ها دریافت نشد."/> </div>}
            </section>
          )}

          {page === "settings" && (
            <section className="section-page"><div className="section-heading"><div><div className="eyebrow"><Settings2 size={14}/> پیکربندی</div><h1>تنظیمات</h1><p>اطلاعات محیط اجرای فعلی رخش</p></div></div>
              <div className="content-card settings-card"><div className="settings-row"><div><strong>موتور مکالمه</strong><span>مدل زبانی محلی از طریق Ollama</span></div><b>Ollama</b></div><div className="settings-row"><div><strong>مدل پیش‌فرض</strong><span>قابل تغییر با متغیر RAKHSH_CHAT_MODEL</span></div><b>Qwen 2.5 · 3B</b></div><div className="settings-row"><div><strong>ذخیره‌سازی</strong><span>تاریخچه گفت‌وگو و داده‌های عامل</span></div><b>SQLite</b></div><div className="settings-row"><div><strong>وضعیت API</strong><span>ارتباط رابط وب با هسته پایتونی</span></div><b className={health==="online"?"text-green":"text-amber"}>{health==="online"?"متصل":"در دسترس نیست"}</b></div></div>
              <div className="warning-note"><ShieldCheck size={18}/><p>این نسخه برای اجرای محلی طراحی شده است. پیش از انتشار عمومی، احراز هویت، محدودسازی درخواست‌ها و مدیریت امن نشست‌ها باید اضافه شوند.</p></div>
            </section>
          )}
        </div>
        <footer className="app-footer"><span>RAKHSH <b>0.4.0</b></span><span>ساخته‌شده برای یک دستیار مستقل و قابل توسعه</span></footer>
      </main>
    </div>
  );
}

function StatCard({icon,label,value,detail,tone}:{icon:ReactNode;label:string;value:string;detail?:string;tone?:string}) {
  return <div className="stat-card"><div className={`stat-icon ${tone||""}`}>{icon}</div><span>{label}</span><strong>{value}</strong><small>{detail}</small></div>;
}

function EmptyState({text}:{text:string}) {
  return <div className="empty-state"><div><CheckCircle2 size={21}/></div><p>{text}</p></div>;
}

export default App;
