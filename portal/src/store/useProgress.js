import { create } from 'zustand';
import { persist } from 'zustand/middleware';

// XP awarded per task type — tunes the "leveling" feel.
export const XP = {
  read: 30,
  lab: 50,
  quiz: 20,
  capstone: 300,
  checklist: 10,
};

// Level curve: XP needed grows each level.
export function levelFromXp(xp) {
  let level = 1;
  let need = 200;
  let remaining = xp;
  let total = 0;
  while (remaining >= need) {
    remaining -= need;
    total += need;
    level += 1;
    need = Math.round(need * 1.35);
  }
  return { level, into: remaining, need, floor: total };
}

const todayKey = () => new Date().toISOString().slice(0, 10);

function computeStreak(days) {
  if (!days || days.length === 0) return 0;
  const set = new Set(days);
  let streak = 0;
  const d = new Date();
  // Allow today OR yesterday to keep an active streak alive.
  if (!set.has(todayKey())) {
    d.setDate(d.getDate() - 1);
    if (!set.has(d.toISOString().slice(0, 10))) return 0;
  }
  for (;;) {
    const key = d.toISOString().slice(0, 10);
    if (set.has(key)) {
      streak += 1;
      d.setDate(d.getDate() - 1);
    } else break;
  }
  return streak;
}

export const useProgress = create(
  persist(
    (set, get) => ({
      profile: null, // { name, avatar, goalPerWeek, createdAt }
      theme: 'dark',
      completed: {}, // taskId -> { type, at }
      notes: {}, // taskId -> string
      activeDays: [], // ['2026-07-04', ...]
      last: null, // { phase, moduleId, taskId, label, to }
      setup: {}, // prerequisite-item id -> true (pre-bootcamp checklist)

      createProfile: (profile) =>
        set({
          profile: { createdAt: new Date().toISOString(), goalPerWeek: 10, ...profile },
        }),
      updateProfile: (patch) =>
        set((s) => ({ profile: { ...s.profile, ...patch } })),

      setTheme: (theme) => set({ theme }),
      toggleTheme: () => set((s) => ({ theme: s.theme === 'dark' ? 'light' : 'dark' })),

      isDone: (taskId) => !!get().completed[taskId],

      toggleTask: (taskId, type) =>
        set((s) => {
          const completed = { ...s.completed };
          if (completed[taskId]) {
            delete completed[taskId];
            return { completed };
          }
          completed[taskId] = { type, at: new Date().toISOString() };
          const day = todayKey();
          const activeDays = s.activeDays.includes(day)
            ? s.activeDays
            : [...s.activeDays, day];
          return { completed, activeDays };
        }),

      setNote: (taskId, text) =>
        set((s) => {
          const notes = { ...s.notes };
          if (!text || !text.trim()) delete notes[taskId];
          else notes[taskId] = text;
          return { notes };
        }),

      setLast: (last) => set({ last }),

      toggleSetup: (id) =>
        set((s) => {
          const setup = { ...s.setup };
          if (setup[id]) delete setup[id];
          else setup[id] = true;
          return { setup };
        }),

      xp: () =>
        Object.values(get().completed).reduce((a, c) => a + (XP[c.type] || 0), 0),
      streak: () => computeStreak(get().activeDays),

      // Count completed among a set of ids.
      countDone: (ids) => {
        const c = get().completed;
        let n = 0;
        for (const id of ids) if (c[id]) n += 1;
        return n;
      },

      exportData: () => {
        const s = get();
        return JSON.stringify(
          {
            version: 1,
            exportedAt: new Date().toISOString(),
            profile: s.profile,
            theme: s.theme,
            completed: s.completed,
            notes: s.notes,
            activeDays: s.activeDays,
            setup: s.setup,
          },
          null,
          2,
        );
      },
      importData: (json) => {
        const data = typeof json === 'string' ? JSON.parse(json) : json;
        set({
          profile: data.profile ?? get().profile,
          theme: data.theme ?? get().theme,
          completed: data.completed ?? {},
          notes: data.notes ?? {},
          activeDays: data.activeDays ?? [],
          setup: data.setup ?? {},
        });
      },
      resetAll: () =>
        set({ completed: {}, notes: {}, activeDays: [], last: null }),
      resetEverything: () =>
        set({
          profile: null,
          completed: {},
          notes: {},
          activeDays: [],
          last: null,
          setup: {},
        }),
    }),
    {
      name: 'qa-harness-portal-v1',
      partialize: (s) => ({
        profile: s.profile,
        theme: s.theme,
        completed: s.completed,
        notes: s.notes,
        activeDays: s.activeDays,
        last: s.last,
        setup: s.setup,
      }),
    },
  ),
);
