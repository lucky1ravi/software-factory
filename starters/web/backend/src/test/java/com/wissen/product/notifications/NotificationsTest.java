package com.wissen.product.notifications;

import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.jayway.jsonpath.JsonPath;
import com.wissen.product.account.Role;
import com.wissen.product.auth.SignedInUser;
import com.wissen.product.notifications.Notifications.News;
import com.wissen.product.support.ApiTest;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.ResultActions;

/** What people are told, and the history as a list. */
class NotificationsTest extends ApiTest {

    @Autowired
    private Notifications notifications;

    private void tell(SignedInUser user, String title) {
        scope.run(user.companyId(),
                () -> notifications.tell(user.companyId(), user.id(), new News("team", title, "", "")));
    }

    private ResultActions ask(SignedInUser user, String path) throws Exception {
        return api.perform(get(path).with(as(user))).andExpect(status().isOk());
    }

    private ResultActions send(SignedInUser user, String path, String body) throws Exception {
        return api.perform(post(path).with(as(user)).with(csrf())
                .contentType(MediaType.APPLICATION_JSON).content(body)).andExpect(status().is2xxSuccessful());
    }

    @Test
    void theBellShowsNewOnesFirstAndWhatComesLaterStaysNew() throws Exception {
        SignedInUser me = company("Bell");
        for (int n = 1; n <= 9; n++) {
            tell(me, "News " + n);
        }
        String latest = ask(me, "/api/notifications/latest").andExpect(jsonPath("$.fresh").value(9))
                .andExpect(jsonPath("$.rows.length()").value(6))
                .andExpect(jsonPath("$.rows[0].title").value("News 9"))
                .andReturn().getResponse().getContentAsString();
        int newest = JsonPath.read(latest, "$.rows[0].id");
        tell(me, "Meanwhile");
        send(me, "/api/notifications/seen", "{\"upTo\":" + newest + "}");
        ask(me, "/api/notifications/latest").andExpect(jsonPath("$.fresh").value(1))
                .andExpect(jsonPath("$.rows[0].title").value("Meanwhile"))
                .andExpect(jsonPath("$.rows[1].seen").value(true))
                .andExpect(jsonPath("$.rows.length()").value(7));
        ask(me, "/api/notifications/page?search=news&size=5&page=2").andExpect(jsonPath("$.found").value(9))
                .andExpect(jsonPath("$.rows.length()").value(4))
                .andExpect(jsonPath("$.counts.new").value(1));
        ask(me, "/api/notifications/page?view=earlier").andExpect(jsonPath("$.found").value(9));
    }

    @Test
    void nobodyReadsOrMarksSomebodyElses() throws Exception {
        SignedInUser me = company("Mine");
        SignedInUser colleague = user(me.companyId(), Role.ADMIN);
        tell(me, "Only for me");
        String mine = ask(me, "/api/notifications/latest").andReturn().getResponse().getContentAsString();
        int id = JsonPath.read(mine, "$.rows[0].id");
        ask(colleague, "/api/notifications/page").andExpect(jsonPath("$.total").value(0));
        for (SignedInUser other : new SignedInUser[] {colleague, company("Others")}) {
            send(other, "/api/notifications/" + id + "/seen", "");
            send(other, "/api/notifications/seen", "{\"upTo\":" + id + "}");
        }
        ask(me, "/api/notifications/latest").andExpect(jsonPath("$.fresh").value(1));
        send(me, "/api/notifications/" + id + "/seen", "");
        ask(me, "/api/notifications/latest").andExpect(jsonPath("$.fresh").value(0));
    }

    @Test
    void theOtherAdminsHearOfANewPersonAndMembersDoNot() throws Exception {
        SignedInUser one = company("Team news");
        SignedInUser two = user(one.companyId(), Role.ADMIN);
        SignedInUser member = user(one.companyId(), Role.MEMBER);
        send(one, "/api/team", """
                {"email":"asha.news@example.com","name":"Asha Rao","role":"MEMBER",
                 "temporaryPassword":"temporary words 1"}""");
        ask(two, "/api/notifications/latest").andExpect(jsonPath("$.rows[0].title").value("ADMIN added Asha Rao to the team"))
                .andExpect(jsonPath("$.rows[0].link").value("/team?search=asha.news%40example.com"));
        ask(one, "/api/notifications/latest").andExpect(jsonPath("$.fresh").value(0));
        ask(member, "/api/notifications/latest").andExpect(jsonPath("$.fresh").value(0));
    }

    @Test
    void theHistoryIsSearchedAndCutIntoPagesByTheDatabase() throws Exception {
        SignedInUser me = company("Past");
        scope.run(me.companyId(), () -> database.sql("""
                        INSERT INTO history (company_id, actor_id, action, subject, happened_at)
                        SELECT :company, :me, CASE WHEN n % 6 = 0 THEN 'signed in with the company login'
                                                   WHEN n % 3 = 0 THEN 'signed in' ELSE 'changed a thing' END,
                               'Thing ' || n, now() - n * interval '1 day' FROM generate_series(1, 60) n
                        """).param("company", me.companyId()).param("me", me.id()).update());
        ask(me, "/api/history/page?size=10").andExpect(jsonPath("$.found").value(60))
                .andExpect(jsonPath("$.counts.sign-ins").value(20))
                .andExpect(jsonPath("$.counts.changes").value(40));
        ask(me, "/api/history/page?since=7&view=changes").andExpect(jsonPath("$.found").value(4));
        ask(me, "/api/history/page?search=THING 6").andExpect(jsonPath("$.found").value(2));
        ask(company("Not theirs"), "/api/history/page").andExpect(jsonPath("$.total").value(0));
        api.perform(get("/api/history/page").with(as(user(me.companyId(), Role.MEMBER))))
                .andExpect(status().isForbidden());
    }
}
