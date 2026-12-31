package com.example.product

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
class HomeScreenTest {
    @get:Rule
    val screen = createComposeRule()

    @Test
    fun `the first screen says that nothing is here yet`() {
        screen.setContent { AppTheme { HomeScreen() } }

        screen.onNodeWithText("Nothing here yet.").assertIsDisplayed()
    }
}
