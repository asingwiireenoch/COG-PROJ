describe('Auth flow + Admin quizzes CRUD', () => {
    const randomId = `e2e-${Date.now()}`;
    const username = `e2e_user_${Date.now()}`;
    const password = 'Test123!';

    it('registers, logs in, opens admin, creates and deletes a quiz, and logs out', () => {
        cy.visit('/');

        // Should show auth dialog by default
        cy.get('[data-cy=auth-username]').should('exist');

        cy.contains('Create account').click();

        cy.get('[data-cy=auth-username]').type(username);
        cy.get('[data-cy=auth-password]').type(password);

        cy.get('[data-cy=auth-submit]').click();

        // After create/login should see username in header
        cy.contains(username).should('exist');

        // Open admin
        cy.get('[data-cy=open-admin]').click();

        // Wait for admin dialog and create a quiz using the form
        cy.contains('Create new quiz');
        cy.get('[data-cy=admin-id]').type(randomId);
        cy.get('[data-cy=admin-title]').type('E2E Quiz Title');
        cy.get('[data-cy=admin-desc]').type('E2E quiz description');
        cy.get('[data-cy=admin-create]').click();

        // verify it appears
        cy.contains('E2E Quiz Title').should('exist');

        // delete it
        // Find the card that contains the title and click its Delete button
        cy.contains('E2E Quiz Title').closest('.MuiCard-root').within(() => {
            cy.contains('Delete').click();
        });

        // It should disappear
        cy.contains('E2E Quiz Title').should('not.exist');

        // logout
        cy.contains(username).click();
        cy.get('button').contains('Log out').click();

        // After logout, auth gate visible again
        cy.contains('Sign in to continue').should('exist');
    });
});
