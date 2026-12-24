<template>
  <div>
    <v-app-bar
      color="surface"
      density="compact"
      :style="instanceBarStyle"
      :extension-height="showInstanceBand ? 22 : undefined"
    >
      <!-- Mobile has no room for the chip, so the name rides in a band below -->
      <template v-slot:extension v-if="showInstanceBand">
        <v-sheet
          :color="instanceColor"
          class="w-100 h-100 d-flex align-center justify-center text-caption font-weight-bold"
          data-testid="instance-band"
        >
          <v-icon icon="mdi-home-account" size="small" class="mr-1"></v-icon>
          {{ instanceName }}
        </v-sheet>
      </template>
      <template v-slot:prepend>
        <v-menu v-if="isMobile" width="200">
          <template v-slot:activator="{ props }">
            <v-app-bar-nav-icon v-bind="props"></v-app-bar-nav-icon>
          </template>
          <v-list>
            <v-list-item
              prepend-icon="mdi-view-dashboard-variant"
              color="selected"
              @click="setAccount(null, True)"
              title="Dashboard"
            ></v-list-item>
            <v-list-item
              prepend-icon="mdi-bank"
              to="/accounts"
              color="selected"
              title="Accounts"
            ></v-list-item>
            <v-list-item
              prepend-icon="mdi-chart-bar"
              to="/forecast"
              color="selected"
              title="Forecast"
            ></v-list-item>
            <v-list-item
              prepend-icon="mdi-bell"
              to="/reminders"
              color="selected"
              title="Reminders"
            ></v-list-item>
            <v-list-item
              prepend-icon="mdi-folder"
              to="/planning"
              color="selected"
              title="Planning"
            ></v-list-item>
            <v-list-item
              prepend-icon="mdi-tag"
              to="/tags"
              color="selected"
              title="Tags"
            ></v-list-item>
            <v-list-item
              prepend-icon="mdi-account-tie"
              to="/payees"
              color="selected"
              title="Payees"
            ></v-list-item>
            <template v-if="authStore.isFullAccess">
              <v-divider class="my-1"></v-divider>
              <v-list-item
                prepend-icon="mdi-database-arrow-up"
                to="/backup"
                color="selected"
                title="Backup & Restore"
              ></v-list-item>
              <v-list-item
                prepend-icon="mdi-file-document-outline"
                to="/logs"
                color="selected"
                title="Logs"
              ></v-list-item>
              <v-list-item
                prepend-icon="mdi-cog"
                href="/admin"
                color="selected"
                title="Settings"
                :disabled="!isOnline"
              ></v-list-item>
            </template>
            <v-divider class="my-1"></v-divider>
            <div class="text-center text-caption text-medium-emphasis py-2">v{{ version }}</div>
          </v-list>
        </v-menu>
        <v-img :width="132" aspect-ratio="1/1" cover src="logov2.png"></v-img>
      </template>
      <v-chip
        v-if="hasInstance && !isMobile"
        :color="instanceColor"
        variant="flat"
        size="small"
        prepend-icon="mdi-home-account"
        class="ml-2 font-weight-bold"
        data-testid="instance-chip"
      >
        {{ instanceName }}
      </v-chip>
      <v-app-bar-title v-if="!isMobile">
        <span class="text-caption font-weight-bold">v{{ version }}</span>
      </v-app-bar-title>
      <v-tooltip text="You're offline — editing disabled" v-if="!isOnline">
        <template v-slot:activator="{ props }">
          <v-icon icon="mdi-wifi-off" color="warning" class="mx-2" v-bind="props"></v-icon>
        </template>
      </v-tooltip>
      <v-tooltip text="Customize Dashboard" location="bottom" v-if="onDashboard">
        <template v-slot:activator="{ props }">
          <v-btn
            icon="mdi-view-dashboard-edit"
            size="small"
            color="primary"
            @click="editorOpen = true"
            v-bind="props"
          />
        </template>
      </v-tooltip>
      <DashboardEditor v-model="editorOpen" />
      <v-btn
        icon="mdi-theme-light-dark"
        @click="handleToggle"
        :color="isDark ? '#F5F5F5' : '#121212'"
        size="small"
      ></v-btn>
      <v-btn icon="mdi-logout" size="small" @click="handleLogout"></v-btn>
      <!-- Desktop: dropdown menu anchored to app bar -->
      <v-menu v-if="mdAndUp" location="start">
        <template v-slot:activator="{ props }">
          <v-btn class="text-none" stacked v-bind="props">
            <v-badge
              :content="messages ? messages.unread_count : 0"
              color="error"
              v-if="messages && messages.unread_count > 0"
            >
              <v-icon icon="mdi-inbox-full"></v-icon>
            </v-badge>
            <v-icon icon="mdi-inbox" v-else></v-icon>
          </v-btn>
        </template>
        <v-card width="500" density="compact">
          <v-card-title class="d-flex align-center pa-3 pb-0">
            <span class="text-subtitle-1">Inbox</span>
            <v-spacer></v-spacer>
            <v-tooltip v-if="pushSupported" :text="pushSubscribed ? 'Disable push notifications' : 'Enable push notifications'">
              <template v-slot:activator="{ props: tipProps }">
                <v-btn
                  v-bind="tipProps"
                  icon
                  :color="pushSubscribed ? 'primary' : 'default'"
                  size="small"
                  variant="text"
                  @click.stop="togglePush"
                  :disabled="!isOnline"
                >
                  <AnimatedIcon
                    :icon="pushSubscribed ? 'mdi-bell' : 'mdi-bell-outline'"
                  />
                </v-btn>
              </template>
            </v-tooltip>
          </v-card-title>
          <v-card-text>
            <v-alert v-if="pushDenied" type="warning" density="compact" class="mb-2 text-body-2">
              Notifications blocked — enable them in your browser settings.
            </v-alert>
            <v-list density="compact" nav>
              <v-list-item
                :prepend-icon="message.unread ? 'mdi-message-text' : 'mdi-message-text-outline'"
                v-for="message in messages.messages"
                :key="message.id"
                :to="message.link || undefined"
                :style="message.link ? 'cursor: pointer' : ''"
              >
                <div :class="['text-body-2 text-wrap', message.unread ? 'font-weight-bold' : '']">
                  {{ message.message }}
                </div>
                <div :class="['text-caption text-medium-emphasis', message.unread ? 'font-weight-bold' : '']">
                  {{ getPrettyDate(message.message_date) }}
                </div>
              </v-list-item>
              <v-list-item v-if="messages.total_count == 0">
                No messages : You're all caught up!
              </v-list-item>
            </v-list>
          </v-card-text>
          <v-card-actions v-if="messages.total_count > 0">
            <v-spacer></v-spacer>
            <v-btn color="primary" @click="markRead" :disabled="!isOnline">Mark All Read</v-btn>
            <v-btn color="primary" @click="deleteAll" :disabled="!isOnline">Delete All</v-btn>
          </v-card-actions>
        </v-card>
      </v-menu>
      <!-- Mobile: dialog avoids activator-relative positioning issues -->
      <template v-else>
        <v-btn class="text-none" stacked @click="inboxOpen = true">
          <v-badge
            :content="messages ? messages.unread_count : 0"
            color="error"
            v-if="messages && messages.unread_count > 0"
          >
            <v-icon icon="mdi-inbox-full"></v-icon>
          </v-badge>
          <v-icon icon="mdi-inbox" v-else></v-icon>
        </v-btn>
        <v-dialog v-model="inboxOpen" max-width="500">
          <v-card density="compact">
            <v-card-title class="d-flex align-center pa-3 pb-0">
              <span class="text-subtitle-1">Inbox</span>
              <v-spacer></v-spacer>
              <v-tooltip v-if="pushSupported" :text="pushSubscribed ? 'Disable push notifications' : 'Enable push notifications'">
                <template v-slot:activator="{ props: tipProps }">
                  <v-btn
                    v-bind="tipProps"
                    icon
                    :color="pushSubscribed ? 'primary' : 'default'"
                    size="small"
                    variant="text"
                    @click.stop="togglePush"
                    :disabled="!isOnline"
                  >
                    <AnimatedIcon
                      :icon="pushSubscribed ? 'mdi-bell' : 'mdi-bell-outline'"
                    />
                  </v-btn>
                </template>
              </v-tooltip>
            </v-card-title>
            <v-card-text>
              <v-alert v-if="pushDenied" type="warning" density="compact" class="mb-2 text-body-2">
                Notifications blocked — enable them in your browser settings.
              </v-alert>
              <v-list density="compact" nav>
                <v-list-item
                  :prepend-icon="message.unread ? 'mdi-message-text' : 'mdi-message-text-outline'"
                  v-for="message in messages.messages"
                  :key="message.id"
                  :to="message.link || undefined"
                  :style="message.link ? 'cursor: pointer' : ''"
                  @click="inboxOpen = false"
                >
                  <div :class="['text-body-2 text-wrap', message.unread ? 'font-weight-bold' : '']">
                    {{ message.message }}
                  </div>
                  <div :class="['text-caption text-medium-emphasis', message.unread ? 'font-weight-bold' : '']">
                    {{ getPrettyDate(message.message_date) }}
                  </div>
                </v-list-item>
                <v-list-item v-if="messages.total_count == 0">
                  No messages : You're all caught up!
                </v-list-item>
              </v-list>
            </v-card-text>
            <v-card-actions v-if="messages.total_count > 0">
              <v-spacer></v-spacer>
              <v-btn color="primary" @click="markRead" :disabled="!isOnline">Mark All Read</v-btn>
              <v-btn color="primary" @click="deleteAll" :disabled="!isOnline">Delete All</v-btn>
            </v-card-actions>
          </v-card>
        </v-dialog>
      </template>
    </v-app-bar>
    <v-navigation-drawer color="primary" rail permanent v-if="mdAndUp">
      <v-list density="compact" nav>
        <v-tooltip text="Dashboard">
          <template v-slot:activator="{ props }">
            <v-list-item
              prepend-icon="mdi-view-dashboard-variant"
              v-bind="props"
              color="selected"
              @click="setAccount(null, True)"
            ></v-list-item>
          </template>
        </v-tooltip>
        <v-tooltip text="Accounts">
          <template v-slot:activator="{ props }">
            <v-list-item
              base-color="surface"
              :active="nav_toggle"
              prepend-icon="mdi-bank"
              @click="nav_toggle = true"
              v-bind="props"
              color="selected"
            ></v-list-item>
          </template>
        </v-tooltip>
        <v-tooltip text="Forecast">
          <template v-slot:activator="{ props }">
            <v-list-item
              prepend-icon="mdi-chart-bar"
              to="/forecast"
              v-bind="props"
              color="selected"
            ></v-list-item>
          </template>
        </v-tooltip>
        <v-tooltip text="Reminders">
          <template v-slot:activator="{ props }">
            <v-list-item
              prepend-icon="mdi-bell"
              to="/reminders"
              v-bind="props"
              color="selected"
            ></v-list-item>
          </template>
        </v-tooltip>
        <v-tooltip text="Planning">
          <template v-slot:activator="{ props }">
            <v-list-item
              base-color="surface"
              :active="!nav_toggle"
              prepend-icon="mdi-folder"
              @click="nav_toggle = false"
              v-bind="props"
              color="selected"
            ></v-list-item>
          </template>
        </v-tooltip>
        <v-tooltip text="Tags">
          <template v-slot:activator="{ props }">
            <v-list-item
              prepend-icon="mdi-tag"
              to="/tags"
              v-bind="props"
              color="selected"
            ></v-list-item>
          </template>
        </v-tooltip>
        <v-tooltip text="Payees">
          <template v-slot:activator="{ props }">
            <v-list-item
              prepend-icon="mdi-account-tie"
              to="/payees"
              v-bind="props"
              color="selected"
            ></v-list-item>
          </template>
        </v-tooltip>
        <v-tooltip text="Backup & Restore" v-if="authStore.isFullAccess">
          <template v-slot:activator="{ props }">
            <v-list-item
              prepend-icon="mdi-database-arrow-up"
              to="/backup"
              v-bind="props"
              color="selected"
            ></v-list-item>
          </template>
        </v-tooltip>
        <v-tooltip text="Logs" v-if="authStore.isFullAccess">
          <template v-slot:activator="{ props }">
            <v-list-item
              prepend-icon="mdi-file-document-outline"
              to="/logs"
              v-bind="props"
              color="selected"
            ></v-list-item>
          </template>
        </v-tooltip>
        <v-tooltip text="Settings" v-if="authStore.isFullAccess">
          <template v-slot:activator="{ props }">
            <v-list-item
              prepend-icon="mdi-cog"
              as="a"
              href="/admin"
              v-bind="props"
              color="selected"
              :disabled="!isOnline"
            ></v-list-item>
          </template>
        </v-tooltip>
      </v-list>
    </v-navigation-drawer>

    <v-navigation-drawer permanent width="250" color="surface" v-if="mdAndUp">
      <AccountsMenu v-if="nav_toggle" />
      <PlanningMenu v-if="!nav_toggle" />
    </v-navigation-drawer>
  </div>
</template>
<script setup>
  import { ref, watch, computed } from "vue";
  import { useDisplay, useTheme } from "vuetify";
  import AccountsMenu from "@/components/AccountsMenu.vue";
  import PlanningMenu from "@/components/PlanningMenu.vue";
  import DashboardEditor from "@/components/DashboardEditor.vue";
  import AnimatedIcon from "@/components/AnimatedIcon.vue";
  import { useMessages } from "@/composables/messagesComposable";
  import { usePushNotifications } from "@/composables/usePushNotifications";
  import { useRouter, useRoute } from "vue-router";
  import { useTransactionsStore } from "@/stores/transactions";
  import { useThemeStore } from "@/stores/themeStore";
  import { useAuthStore } from "@/stores/auth";
  import { useOnlineStatus } from "@/composables/useOnlineStatus";
  import { useInstance } from "@/composables/instanceComposable";

  const route = useRoute();
  const editorOpen = ref(false);
  const inboxOpen = ref(false);
  const onDashboard = computed(() => route.name === "dashboard");

  const theme = useTheme();
  const themeStore = useThemeStore();

  theme.change(themeStore.currentTheme);

  const isDark = computed({
    get: () => themeStore.currentTheme === "myCustomDarkTheme",
    set: value => {
      themeStore.setTheme(value ? "myCustomDarkTheme" : "myCustomLightTheme");
    },
  });

  const transactions_store = useTransactionsStore();
  const router = useRouter();
  const version = import.meta.env.VITE_APP_VERSION;

  const { messages, markRead, deleteAll } = useMessages();
  const { mdAndUp, smAndDown } = useDisplay();
  const isMobile = smAndDown;
  const { instanceName, instanceColor, hasInstance } = useInstance();
  const showInstanceBand = computed(() => hasInstance.value && isMobile.value);
  const instanceBarStyle = computed(() =>
    hasInstance.value && !isMobile.value
      ? { borderBottom: `4px solid ${instanceColor.value}` }
      : undefined,
  );
  const authStore = useAuthStore();
  const nav_toggle = ref(true);
  const { isOnline } = useOnlineStatus();

  const {
    isSupported: pushSupported,
    isSubscribed: pushSubscribed,
    permissionDenied: pushDenied,
    checkStatus: checkPushStatus,
    subscribe: subscribePush,
    unsubscribe: unsubscribePush,
  } = usePushNotifications();

  checkPushStatus();

  async function togglePush() {
    if (pushSubscribed.value) {
      await unsubscribePush();
    } else {
      await subscribePush();
    }
  }

  const setAccount = (account, forecast) => {
    transactions_store.resetFilters();
    transactions_store.pageinfo.account_id = account;
    transactions_store.pageinfo.forecast = forecast;
    transactions_store.pageinfo.maxdays = 14;
    transactions_store.pageinfo.view_type = 2;
    router.push({ name: "dashboard" });
  };

  const getPrettyDate = uglyDate => {
    const newDate = new Date(uglyDate);
    const formattedDate = newDate.toLocaleString("en-US");
    return formattedDate;
  };

  watch(
    () => themeStore.currentTheme,
    newTheme => {
      theme.change(newTheme);
    },
  );

  function handleToggle() {
    themeStore.toggleTheme();
  }

  async function handleLogout() {
    await authStore.logout();
    // Full page reload clears all SPA state and bfcache — ensures
    // the back button cannot restore an authenticated page after logout.
    window.location.href = "/login";
  }
</script>
