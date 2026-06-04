import { useState, useCallback } from "react";

let _counter = Date.now();
const newId = () => ++_counter;

function blankChat() {
  return { id: newId(), title: "New Chat", messages: [], createdAt: new Date().toISOString() };
}

function loadFromStorage() {
  try {
    const raw = localStorage.getItem("rag-chats");
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed) || parsed.length === 0) return null;
    return parsed;
  } catch {
    return null;
  }
}

function saveToStorage(chats) {
  try {
    // Only persist last 50 chats, trimming oldest messages to avoid quota
    const trimmed = chats.slice(0, 50).map((c) => ({
      ...c,
      messages: c.messages.slice(-100),
    }));
    localStorage.setItem("rag-chats", JSON.stringify(trimmed));
  } catch {
    // Quota exceeded – silently ignore
  }
}

export function useChats() {
  const [chats, setChatsRaw] = useState(() => loadFromStorage() || [blankChat()]);
  const [activeChatId, setActiveChatId] = useState(() => {
    const stored = loadFromStorage();
    return stored?.[0]?.id ?? chats[0]?.id;
  });

  const setChats = useCallback((updater) => {
    setChatsRaw((prev) => {
      const next = typeof updater === "function" ? updater(prev) : updater;
      saveToStorage(next);
      return next;
    });
  }, []);

  const activeChat = chats.find((c) => c.id === activeChatId) || chats[0];

  const newChat = useCallback(() => {
    const chat = blankChat();
    setChats((prev) => [chat, ...prev]);
    setActiveChatId(chat.id);
    return chat.id;
  }, [setChats]);

  const selectChat = useCallback((id) => setActiveChatId(id), []);

  const updateChat = useCallback(
    (id, updater) => {
      setChats((prev) => prev.map((c) => (c.id === id ? { ...c, ...updater(c) } : c)));
    },
    [setChats]
  );

  const deleteChat = useCallback(
    (id) => {
      setChats((prev) => {
        const next = prev.filter((c) => c.id !== id);
        if (next.length === 0) {
          const fresh = blankChat();
          setActiveChatId(fresh.id);
          return [fresh];
        }
        if (id === activeChatId) setActiveChatId(next[0].id);
        return next;
      });
    },
    [activeChatId, setChats]
  );

  const clearAllChats = useCallback(() => {
    const fresh = blankChat();
    setChats([fresh]);
    setActiveChatId(fresh.id);
  }, [setChats]);

  const appendMessage = useCallback(
    (chatId, message) => {
      updateChat(chatId, (c) => {
        const isFirst = c.messages.length === 0 && message.role === "user";
        return {
          title: isFirst
            ? message.content.slice(0, 40) + (message.content.length > 40 ? "…" : "")
            : c.title,
          messages: [...c.messages, message],
        };
      });
    },
    [updateChat]
  );

  return {
    chats,
    activeChat,
    activeChatId,
    newChat,
    selectChat,
    deleteChat,
    clearAllChats,
    appendMessage,
  };
}